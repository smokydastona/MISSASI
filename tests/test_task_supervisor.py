import asyncio
import unittest

from MISSASI.services.tasks import (
    TaskQueueFull,
    TaskSupervisor,
    TaskSupervisorClosed,
)


class TaskSupervisorTests(unittest.IsolatedAsyncioTestCase):
    async def asyncTearDown(self) -> None:
        if hasattr(self, "supervisor"):
            await self.supervisor.close()

    async def test_bounded_queue_rejects_without_creating_work(self) -> None:
        self.supervisor = TaskSupervisor(workers=1, queue_size=1)
        await self.supervisor.start()
        started = asyncio.Event()
        release = asyncio.Event()

        async def blocked() -> str:
            started.set()
            await release.wait()
            return "blocked"

        first = self.supervisor.submit("first", blocked)
        await started.wait()
        second = self.supervisor.submit(
            "second", lambda: asyncio.sleep(0, result="second")
        )
        with self.assertRaises(TaskQueueFull):
            self.supervisor.submit("third", lambda: asyncio.sleep(0, result="third"))
        release.set()
        self.assertEqual(await first, "blocked")
        self.assertEqual(await second, "second")
        self.assertEqual(self.supervisor.describe()["rejected"], 1)

    async def test_timeout_and_failure_are_reported(self) -> None:
        self.supervisor = TaskSupervisor(default_timeout=0.01)
        await self.supervisor.start()

        async def slow() -> None:
            await asyncio.sleep(1)

        with self.assertRaises(TimeoutError):
            await self.supervisor.submit("slow", slow)

        async def fail() -> None:
            raise ValueError("bad")

        with self.assertRaisesRegex(ValueError, "bad"):
            await self.supervisor.submit("bad-real", fail)
        self.assertEqual(self.supervisor.describe()["timed_out"], 1)
        self.assertEqual(self.supervisor.describe()["failed"], 1)

    async def test_close_cancels_queued_work_and_rejects_new_work(self) -> None:
        self.supervisor = TaskSupervisor(workers=1, queue_size=2)
        await self.supervisor.start()
        gate = asyncio.Event()

        async def blocked() -> None:
            await gate.wait()

        running = self.supervisor.submit("running", blocked)
        queued = self.supervisor.submit("queued", lambda: asyncio.sleep(0))
        await asyncio.sleep(0)
        close_task = asyncio.create_task(self.supervisor.close())
        await asyncio.sleep(0)
        self.assertTrue(queued.cancelled())
        gate.set()
        await close_task
        with self.assertRaises(TaskSupervisorClosed):
            self.supervisor.submit("after-close", lambda: asyncio.sleep(0))
        await running


if __name__ == "__main__":
    unittest.main()
