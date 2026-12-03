import unittest

from src.domain.entities import JobStatus, ProcessingJob, SourceType
from src.domain.states import InvalidStateTransitionError


class TestJobState(unittest.TestCase):
    def _make_job(self, status: JobStatus = JobStatus.PENDING) -> ProcessingJob:
        return ProcessingJob(source_type=SourceType.PLAYLIST_URL, source_ref='{"playlist":"https://x.com","mp3":[]}', status=status)

    def test_valid_transitions_pending_to_completed(self):
        job = self._make_job()
        self.assertEqual(job.status, JobStatus.PENDING)
        self.assertFalse(job.state.is_terminal())

        job.start(step="separate_vocals")
        self.assertEqual(job.status, JobStatus.RUNNING)
        self.assertEqual(job.current_step, "separate_vocals")

        job.complete()
        self.assertEqual(job.status, JobStatus.COMPLETED)
        self.assertTrue(job.state.is_terminal())
        self.assertIsNotNone(job.finished_at)

    def test_valid_transition_running_to_failed(self):
        job = self._make_job(JobStatus.RUNNING)
        job.fail("ffmpeg error")
        self.assertEqual(job.status, JobStatus.FAILED)
        self.assertEqual(job.error_message, "ffmpeg error")
        self.assertTrue(job.state.is_terminal())

    def test_invalid_transitions_raise(self):
        pending = self._make_job(JobStatus.PENDING)
        with self.assertRaises(InvalidStateTransitionError):
            pending.complete()
        with self.assertRaises(InvalidStateTransitionError):
            pending.fail("boom")

        completed = self._make_job(JobStatus.COMPLETED)
        with self.assertRaises(InvalidStateTransitionError):
            completed.start()
        with self.assertRaises(InvalidStateTransitionError):
            completed.fail("boom")

        failed = self._make_job(JobStatus.FAILED)
        with self.assertRaises(InvalidStateTransitionError):
            failed.start()
