#!/usr/bin/env python
"""Extract data from a Service Bus topic and loading to blob storage."""
import asyncio
import datetime
import logging
import os
import sys
import time

import azure.storage
import azure.storage.blob
import smart_open
from azure.servicebus import ServiceBusMessage, ServiceBusSubQueue
from azure.servicebus.aio import AutoLockRenewer, ServiceBusClient
from azure.servicebus.exceptions import MessageLockLostError, ServiceBusError

MAX_EMPTY_RECEIVES = int(os.getenv('MAX_EMPTY_RECEIVES', '3'))
MAX_MESSAGES_IN_BATCH = int(os.getenv('MAX_MESSAGES_IN_BATCH', '500'))
MAX_RUNTIME_SECONDS = int(os.getenv('MAX_RUNTIME_SECONDS', '0'))
WAIT_TIME_SECONDS = int(os.getenv('WAIT_TIME_SECONDS', '5'))
logging.basicConfig()
logger = logging.getLogger('sbt2sa')
_message_count = 0


class LoadURI:
    """
    A class for helping with the load URI.

    Parameters
    ----------
    container_name : str
        The name of the container.
    topics_directory : str
        The name of the top-level directory in the container.
    topic_name : str
        The name of the topic to extract data from.
    path_format : str
        The path format to be appended to the topics_directory.
    """

    def __init__(self, container_name: str, topics_directory: str, topic_name: str, path_format: str):
        self.container_name = container_name
        self.topics_directory = topics_directory
        self.topic_name = topic_name
        self.path_format = path_format
        self.prefix = f'azure://{self.container_name}/{self.topics_directory}/{self.topic_name}/'

    def uri(self, offset: int, timestamp: datetime.datetime) -> str:
        """
        Generate the path for the uniform resource identifer (URI).

        Parameters
        ----------
        offset : int
            The offset of the latest message on the topic.
        timestamp : datetime.datetime
            The timestamp of the latest message on the topic.

        Returns
        -------
        str
            The URI to load the data to.
        """
        path_format = self.path_format \
            .replace('YYYY', str(timestamp.year)) \
            .replace('MM', f'{timestamp.month:02}') \
            .replace('dd', f'{timestamp.day:02}') \
            .replace('HH', f'{timestamp.hour:02}') \
            .replace('mm', f'{timestamp.minute:02}')
        uri = self.prefix + path_format + f'/{self.topic_name}+{offset:019}.bin.gz'
        return uri


class Extractor:
    """Extract data from Service Bus."""

    def __init__(self, connection_string: str, topic_name: str, subscription_name: str,
                 check_for_dead_letter_messages: bool, thread_number: int):
        self.finished = False
        self.client = ServiceBusClient.from_connection_string(connection_string)
        self.topic_name = topic_name
        self.subscription_name = subscription_name
        self.receiver = self.client.get_subscription_receiver(
            topic_name,
            subscription_name,
            prefetch_count=MAX_MESSAGES_IN_BATCH * 2
        )
        self.renewer = AutoLockRenewer()
        self.empty_receive_count = 0
        self.check_for_dead_letter_messages = check_for_dead_letter_messages
        self.thread_number = thread_number

    async def accept_messages(self, messages: list[ServiceBusMessage]) -> None:
        """Accept the messages in the current buffer."""
        if not messages:
            return

        results = await asyncio.gather(
            *(self.receiver.complete_message(message) for message in messages),
            return_exceptions=True
        )

        errors = [result for result in results if isinstance(result, BaseException)]
        for message, result in zip(messages, results):
            if isinstance(result, MessageLockLostError):
                logger.warning(
                    f'{self.topic_name} - Message {message.message_id} lock lost: {result} ({self.thread_number})'
                )

        errors = [error for error in errors if not isinstance(error, MessageLockLostError)]
        if errors:
            raise errors[0]

    async def close(self) -> None:
        """Close the Service Bus Resources."""
        try:
            await self.renewer.close()
        except (AttributeError, ServiceBusError) as ex:
            logger.warning(f'An error occurred while closing the renewer: {ex} ({self.thread_number})')

        try:
            await self.receiver.close()
        except (AttributeError, ServiceBusError) as ex:
            logger.warning(f'An error occurred while closing the receiver: {ex} ({self.thread_number})')

        try:
            await self.client.close()
        except (AttributeError, ServiceBusError) as ex:
            logger.warning(f'An error occurred while closing the client: {ex} ({self.thread_number})')

    async def dlq_has_messages(self) -> bool:
        """
        Check if there are dead-letter messages on the subscription.

        Returns
        -------
        bool
            True if there are dead-letter messages present.
        """
        if not self.check_for_dead_letter_messages:
            logger.debug('Dead-letter checking is disabled.')
            return False

        logger.debug(
            f'Checking for dead-letter messages on {self.topic_name}/{self.subscription_name} ({self.thread_number})'
        )
        async with self.client.get_subscription_receiver(
            topic_name=self.topic_name,
            subscription_name=self.subscription_name,
            sub_queue=ServiceBusSubQueue.DEAD_LETTER
        ) as dlq_receiver:
            msgs = await dlq_receiver.peek_messages(max_message_count=1)

        response = len(msgs) > 0

        if response:
            logger.warning(
                f'There are dead-letter messages on {self.topic_name}/{self.subscription_name} ({self.thread_number})'
            )

        return response

    async def get_messages(self) -> list[ServiceBusMessage]:
        """
        Get messages from the topic/subscription.

        Returns
        -------
        list
            A list of messages.
        """
        await self.dlq_has_messages()
        messages = await self.receiver.receive_messages(
            max_message_count=MAX_MESSAGES_IN_BATCH,
            max_wait_time=WAIT_TIME_SECONDS
        )

        # The default lock is 30 seconds. We extend that to be auto-renewed for
        # 2 minutes.
        for message in messages:
            self.renewer.register(self.receiver, message, max_lock_renewal_duration=120)

        if len(messages) == 0:
            self.empty_receive_count += 1
            logger.debug(f'No messages received.  Empty count: {self.empty_receive_count} ({self.thread_number})')
            if self.empty_receive_count >= MAX_EMPTY_RECEIVES:
                self.finished = True
        else:
            self.empty_receive_count = 0

        return messages


class Loader:
    """Load messages onto blob storage."""

    def __init__(self, connection_string: str, container_name: str, topics_dir: str, topic_name: str, path_format: str):
        self.connection_string = connection_string
        self.container_name = container_name
        self.topics_dir = topics_dir
        self.topic_name = topic_name
        self.path_format = path_format
        client = azure.storage.blob.BlobServiceClient.from_connection_string(self.connection_string)
        self.transport_params = {
            'client': client
        }
        self.path = None

    def load(self, messages: list[ServiceBusMessage]) -> None:
        """
        Load messages into blob storage.

        Parameters
        ----------
        messages : list[ServiceBusMessage]
            The messages to be loaded.
        """
        if len(messages) == 0:
            return

        first_message_in_batch = messages[-1]
        timestamp = first_message_in_batch.enqueued_time_utc
        offset = first_message_in_batch.sequence_number
        uri = LoadURI(
            container_name=self.container_name,
            topics_directory=self.topics_dir,
            topic_name=self.topic_name,
            path_format=self.path_format
        )
        uri = uri.uri(offset=offset, timestamp=timestamp)
        self.path = uri

        with smart_open.open(uri, 'wb', transport_params=self.transport_params) as stream:
            for message in messages:
                body = b''.join(message.body)
                stream.write(body + b'\n')


def get_environment_variable(key_name: str, default=None, required=False) -> str:
    """
    Get and environment variable value.

    Parameters
    ----------
    key_name : str
        The name of the environment variable.
    default : str
        The value to set if key_name is not set and required is false.
    required : bool, optional
        If set to true and the variable is not set, exit with error.
        Default is false.

    Returns
    -------
    str
        The value of the environment variable.
    """
    value = os.getenv(key_name)

    if required and value is None:
        logging.error(f'Missing required environment variable "{key_name}".')
        sys.exit(2)
    elif value is None and default is not None:
        value = default

    return value


def is_max_runtime_exceeded(start_time: float) -> bool:
    """
    Check if the runtime is set and if so, has it been exceeded.

    Parameters
    ----------
    start_time : float
        The time that the process started at.

    Returns
    -------
    bool
        False if MAX_RUNTIME_SECONDS is set to zero or the process is still
        within the max allowed time. True if the time has been exceeded.
    """
    if MAX_RUNTIME_SECONDS == 0:
        return False

    process_time = time.monotonic() - start_time
    return process_time >= MAX_RUNTIME_SECONDS


async def _main(
    topic_name: str = None,
    subscription_name: str = None,
    thread_number: int = None
) -> int:
    """Control the main processing."""
    log_level = os.getenv('LOG_LEVEL', 'WARN')
    logger.setLevel(log_level)
    logger.debug(
        f'Log level is {logging.getLevelName(logger.getEffectiveLevel())}.'
    )

    container_name = get_environment_variable(
        'CONTAINER_NAME',
        required=True
    )
    path_format = get_environment_variable('PATH_FORMAT', default='')
    sa_connection_string = get_environment_variable(
        'STORAGE_ACCOUNT_CONNECTION_STRING',
        required=True
    )
    sbns_connection_string = get_environment_variable(
        'SERVICE_BUS_CONNECTION_STRING',
        required=True
    )
    subscription_name = subscription_name or get_environment_variable(
        'SUBSCRIPTION_NAME',
        required=True
    )
    topics_dir = get_environment_variable('TOPICS_DIR', default='topics')
    topic_name = topic_name or get_environment_variable(
        'TOPIC_NAME',
        required=True
    )
    check_for_dead_letter_messages = (
        get_environment_variable(
            'CHECK_FOR_DL_MESSAGES',
            default='0'
        ) == '1'
    )

    extractor = Extractor(
        sbns_connection_string,
        topic_name,
        subscription_name,
        check_for_dead_letter_messages,
        thread_number
    )
    loader = Loader(
        sa_connection_string,
        container_name,
        topics_dir,
        topic_name,
        path_format
    )

    message_count = 0
    start_time = time.monotonic()
    consecutive_errors = 0

    try:
        while not extractor.finished:
            if is_max_runtime_exceeded(start_time):
                logger.warning(
                    f'Max runtime of {MAX_RUNTIME_SECONDS} seconds exceeded '
                    f'for {topic_name}. Breaking early ({thread_number}).'
                )
                break

            try:
                messages = await extractor.get_messages()
                await asyncio.to_thread(loader.load, messages)
                await extractor.accept_messages(messages)
                message_count += len(messages)
                consecutive_errors = 0
            except ServiceBusError as ex:
                consecutive_errors += 1
                logger.warning(f'{topic_name} - {ex}')

                if consecutive_errors >= 3:
                    raise
    finally:
        await extractor.close()

    logger.info(
        f'A total of {message_count:,} messages were loaded to blob storage '
        f'for {topic_name} ({thread_number}).'
    )

    return message_count


def main() -> None:
    """Control the main processing."""
    asyncio.run(_main())


def main_wrapper(
    topic_name: str = None,
    subscription_name: str = None,
    thread_number: int = None
) -> int:
    """
    Call main from outside of the Azure Function App tooling.

    Returns
    -------
    int
        The number of records written to file.
    """
    return asyncio.run(
        _main(
            topic_name=topic_name,
            subscription_name=subscription_name,
            thread_number=thread_number
        )
    )
