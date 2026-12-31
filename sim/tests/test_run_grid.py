"""``run_grid`` result collection: order, callbacks, failures, exceptions.

``run_point`` is stubbed, so no simulator or PDK is needed.

Run from ``sim/``: ``python3 -m unittest discover -s tests -t .``
"""

from __future__ import annotations

import threading
import unittest
from pathlib import Path
from unittest import mock

from harness import runner
from harness.corners import CORNERS, PvtPoint

POINTS = [PvtPoint(corner=CORNERS["tt"], temp_c=t, vdd=1.2) for t in (-40.0, 27.0)]


def _result(point: PvtPoint, status: str = "ok") -> runner.PointResult:
    return runner.PointResult(point=point, status=status)


def _run(run_point, points=POINTS, **kwargs) -> list[runner.PointResult]:
    with mock.patch.object(runner, "run_point", run_point):
        return runner.run_grid(None, None, points, Path("unused"), **kwargs)


class RunGrid(unittest.TestCase):
    def test_returns_grid_order_and_keeps_failed_points(self):
        for jobs in (1, 2):
            with self.subTest(jobs=jobs):
                results = _run(
                    lambda tb, pdk, point, *a, **k: _result(
                        point, "failed" if point is POINTS[0] else "ok"),
                    jobs=jobs,
                )
                self.assertEqual([r.point for r in results], POINTS)
                self.assertEqual([r.status for r in results], ["failed", "ok"])

    def test_callback_fires_on_completion_in_the_worker_thread(self):
        second_reported = threading.Event()
        threads, seen = {}, []

        def run_point(tb, pdk, point, *args, **kwargs):
            threads[point.temp_c] = threading.get_ident()
            if point is POINTS[0]:  # held until the second point is reported
                self.assertTrue(second_reported.wait(timeout=10))
            return _result(point)

        def on_result(result):
            self.assertEqual(threading.get_ident(), threads[result.point.temp_c])
            seen.append(result.point)
            if result.point is POINTS[1]:
                second_reported.set()

        results = _run(run_point, jobs=2, on_result=on_result)
        self.assertEqual(seen, [POINTS[1], POINTS[0]])
        self.assertEqual([r.point for r in results], POINTS)

    def test_empty_grid(self):
        for jobs in (1, 2):
            with self.subTest(jobs=jobs):
                self.assertEqual(_run(mock.Mock(), points=[], jobs=jobs), [])

    def test_duplicate_points_are_refused_before_launch(self):
        for jobs in (1, 2):
            with self.subTest(jobs=jobs):
                run_point = mock.Mock()
                with self.assertRaises(ValueError):
                    _run(run_point, points=[POINTS[0], POINTS[0]], jobs=jobs)
                run_point.assert_not_called()

    def test_worker_and_callback_exceptions_propagate(self):
        error = RuntimeError("boom")

        def ok(tb, pdk, point, *args, **kwargs):
            return _result(point)

        for jobs in (1, 2):
            for name, run_point, on_result in (
                ("worker", mock.Mock(side_effect=error), None),
                ("callback", ok, mock.Mock(side_effect=error)),
            ):
                with self.subTest(jobs=jobs, source=name):
                    with self.assertRaises(RuntimeError) as caught:
                        _run(run_point, jobs=jobs, on_result=on_result)
                    self.assertIs(caught.exception, error)


if __name__ == "__main__":
    unittest.main()
