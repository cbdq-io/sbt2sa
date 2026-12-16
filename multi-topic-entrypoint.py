#!/usr/bin/env python
"""A shim for the ghcr.io/cbdq-io/func-sbt-to-blob image to run multiple topics."""
import os
import signal
from concurrent.futures import ThreadPoolExecutor
from threading import current_thread

from prometheus_client import Counter, start_http_server

import SBT2Blob


class Archivist:
    """
    A class for archiving multiple topics and subscriptions.

    Parameters
    ----------
    topics_and_subscriptions : str
        A string of comma separated values that are themselves colon
        separated values for topic and subscription.

    Attributes
    ----------
    thread_count : int
        The maximum number of topics/subscriptions to process concurrently.
    """

    def __init__(
        self,
        topics_and_subscriptions: str = os.getenv(
            'TOPICS_AND_SUBSCRIPTIONS',
            ''
        )
    ) -> None:
        self._topics_and_subscriptions = []
        self._is_running = True
        self.topics_and_subscriptions(topics_and_subscriptions)

        signal.signal(signal.SIGINT, self.stop)
        signal.signal(signal.SIGTERM, self.stop)

        prom_metric_prefix = os.getenv(
            'PROMETHEUS_METRIC_NAME_PREFIX',
            ''
        )
        self.prom_files_counter = Counter(
            f'{prom_metric_prefix}file_count',
            'The number of files processed.'
        )
        self.prom_messages_counter = Counter(
            f'{prom_metric_prefix}message_count',
            'The number of messages processed.'
        )
        self.prometheus_port = int(
            os.getenv('PROMETHEUS_PORT', '8000')
        )
        self.thread_count = int(
            os.getenv('THREAD_COUNT', '1')
        )

    def archive(self, topic_and_subscription: tuple[str, str]) -> int:
        """
        Archive one topic/subscription pair.

        Parameters
        ----------
        topic_and_subscription : tuple[str, str]
            The topic and subscription names.

        Returns
        -------
        int
            The number of messages processed.
        """
        topic_name, subscription_name = topic_and_subscription
        thread_number = int(current_thread().name.rsplit('_', 1)[1])

        return SBT2Blob.main_wrapper(
            topic_name=topic_name,
            subscription_name=subscription_name,
            thread_number=thread_number
        )

    def run(self) -> None:
        """Run the class until a signal is received."""
        start_http_server(self.prometheus_port)

        with ThreadPoolExecutor(
            max_workers=self.thread_count,
            thread_name_prefix='archivist'
        ) as executor:
            while self._is_running:
                message_counts = executor.map(
                    self.archive,
                    self.topics_and_subscriptions()
                )

                for message_count in message_counts:
                    if message_count:
                        self.prom_files_counter.inc()

                    self.prom_messages_counter.inc(message_count)

    def stop(self, signum, frame) -> None:
        """Handle a signal if received to initiate a stop."""
        self._is_running = False

    def topics_and_subscriptions(
        self,
        topics_and_subscriptions: str = None
    ) -> list[tuple[str, str]]:
        """
        Get or set the topics and subscriptions.

        Parameters
        ----------
        topics_and_subscriptions : str, optional
            A string of comma separated values that are themselves colon
            separated values for topic and subscription, by default None

        Returns
        -------
        list[tuple[str, str]]
            A list of tuples where the first element is the topic name and the
            second element is the subscription name.
        """
        if topics_and_subscriptions is not None:
            self._topics_and_subscriptions = []
            items = topics_and_subscriptions.split(',')

            for item in items:
                topic_name, subscription_name = item.split(':')
                self._topics_and_subscriptions.append(
                    (topic_name, subscription_name)
                )

        return self._topics_and_subscriptions


if __name__ == '__main__':
    widget = Archivist()
    widget.run()
