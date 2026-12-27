import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

from console import constants as cons
from console.console import (
    display_task_details,
    display_tasks,
    display_tasks_stats,
    get_days_left_style,
    main,
    show_help,
)
from tasks import storage
from tasks.tracker import (
    Tracker,
    _generate_id,
    _is_valid_due_date,
    _is_valid_priority,
    _is_valid_task,
    get_days_left,
    is_valid_id,
    is_valid_sort_order,
    is_valid_status,
)


class TestConstants(unittest.TestCase):
    def test_required_keys_exist(self):
        self.assertTrue({"todo", "in-progress", "done"}.issubset(cons.STATUS_STYLES))
        self.assertTrue({"todo", "in-progress", "done"}.issubset(cons.STATUS_MESSAGES))
        self.assertTrue({"low", "medium", "high"}.issubset(cons.PRIORITY_STYLES))
        self.assertTrue({"low", "medium", "high"}.issubset(cons.PRIORITY_MESSAGES))
        self.assertTrue({"id", "due", "cat", "prio"}.issubset(cons.SORT_TITLES))
        self.assertTrue(
            {"completed", "overdue", "urgent", "soon", "normal", "none"}.issubset(
                cons.DAYS_LEFT_STYLES
            )
        )
        self.assertEqual(len(cons.STATS_KEYS), 5)
        self.assertGreaterEqual(len(cons.COMMANDS), 1)


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_db_dir = Path(self.temp_dir.name) / "database"
        self.temp_tasks_file = self.temp_db_dir / "tasks.json"
        self.dir_patcher = patch.object(storage, "_DATABASE_DIR", self.temp_db_dir)
        self.file_patcher = patch.object(storage, "_TASKS_FILE", self.temp_tasks_file)
        self.dir_patcher.start()
        self.file_patcher.start()

    def tearDown(self):
        self.dir_patcher.stop()
        self.file_patcher.stop()
        self.temp_dir.cleanup()

    def test_load_missing_file_returns_empty_dict(self):
        self.assertEqual(storage.load_tasks(), {})
        self.assertTrue(self.temp_db_dir.exists())

    def test_save_and_load_round_trip(self):
        sample = {
            "1": {
                "task_description": "Write tests",
                "status": "todo",
                "priority": "high",
                "created_at": "2026-12-27 12:00:00",
            }
        }
        storage.save_updated_tasks(sample)
        self.assertEqual(storage.load_tasks(), sample)

    def test_load_invalid_json_returns_empty_dict(self):
        self.temp_db_dir.mkdir(parents=True, exist_ok=True)
        self.temp_tasks_file.write_text("{not valid json", encoding="UTF-8")
        self.assertEqual(storage.load_tasks(), {})

    def test_load_non_dict_json_raises_type_error(self):
        self.temp_db_dir.mkdir(parents=True, exist_ok=True)
        self.temp_tasks_file.write_text(json.dumps(["not", "a", "dict"]), encoding="UTF-8")
        with self.assertRaises(TypeError):
            storage.load_tasks()


class TestTrackerHelpers(unittest.TestCase):
    def test_get_days_left(self):
        today = date.today()
        self.assertEqual(get_days_left(""), "-")
        self.assertEqual(get_days_left("-"), "-")
        self.assertEqual(get_days_left(today.strftime("%Y-%m-%d")), "0")
        self.assertEqual(get_days_left((today + timedelta(days=3)).strftime("%Y-%m-%d")), "3")
        self.assertEqual(get_days_left((today - timedelta(days=1)).strftime("%Y-%m-%d")), "Overdue")

    def test_is_valid_due_date(self):
        self.assertEqual(_is_valid_due_date(" 2026-12-31 "), "2026-12-31")
        with self.assertRaises(ValueError):
            _is_valid_due_date("31-12-2026")
        with self.assertRaises(ValueError):
            _is_valid_due_date("2026-02-30")

    def test_is_valid_sort_order(self):
        self.assertEqual(is_valid_sort_order(" DUE "), "due")
        with self.assertRaises(ValueError):
            is_valid_sort_order("date")

    def test_is_valid_task(self):
        self.assertEqual(_is_valid_task("buy bote"), "Buy bote")
        with self.assertRaises(ValueError):
            _is_valid_task("   ")

    def test_generate_id(self):
        self.assertEqual(_generate_id([]), "1")
        self.assertEqual(_generate_id(["1", "4", "10"]), "11")

    def test_is_valid_id(self):
        self.assertEqual(is_valid_id(" 2 ", ["1", "2"]), "2")
        with self.assertRaises(ValueError):
            is_valid_id("   ", ["1", "2"])
        with self.assertRaises(ValueError):
            is_valid_id("99", ["1", "2"])

    def test_is_valid_status(self):
        self.assertEqual(is_valid_status(" In-Progress "), "in-progress")
        with self.assertRaises(ValueError):
            is_valid_status("completed")

    def test_is_valid_priority(self):
        self.assertEqual(_is_valid_priority(None), "low")
        self.assertEqual(_is_valid_priority(" HIGH "), "high")
        with self.assertRaises(ValueError):
            _is_valid_priority("urgent")


class TestTracker(unittest.TestCase):
    def setUp(self):
        self.load_patcher = patch("tasks.tracker.load_tasks", return_value={})
        self.save_patcher = patch("tasks.tracker.save_updated_tasks")
        self.mock_load = self.load_patcher.start()
        self.mock_save = self.save_patcher.start()
        self.tracker = Tracker()

    def tearDown(self):
        self.load_patcher.stop()
        self.save_patcher.stop()

    def test_add_update_mark_priority_due(self):
        self.tracker.add_task("study python")
        self.assertEqual(self.tracker.tasks["1"]["task_description"], "Study python")
        self.assertEqual(self.tracker.tasks["1"]["status"], "todo")
        self.assertEqual(self.tracker.tasks["1"]["priority"], "low")

        self.assertEqual(self.tracker.update_task("1", "master python"), "1")
        self.assertEqual(self.tracker.tasks["1"]["task_description"], "Master python")
        self.assertIn("updated_at", self.tracker.tasks["1"])

        self.assertEqual(self.tracker.mark_task_status("1", "done"), "done")
        self.assertEqual(self.tracker.mark_task_priority("1", "high"), "high")
        self.assertEqual(self.tracker.set_due_date("1", "2026-12-31"), "2026-12-31")
        self.assertEqual(self.tracker.tasks["1"]["due_date"], "2026-12-31")

    def test_list_search_details(self):
        self.tracker.add_task("buy groceries", "medium")
        self.tracker.add_task("read book", "low")
        self.tracker.mark_task_status("2", "done")

        self.assertEqual(list(self.tracker.list_tasks().keys()), ["1", "2"])
        self.assertEqual(list(self.tracker.list_tasks("done").keys()), ["2"])
        self.assertEqual(list(self.tracker.search_tasks("GROCERIES").keys()), ["1"])

        with self.assertRaises(ValueError):
            self.tracker.search_tasks("   ")

        task_id, task_info = self.tracker.get_task_details("1")
        self.assertEqual(task_id, "1")
        self.assertEqual(task_info["task_description"], "Buy groceries")

    def test_sort_tasks_all_modes(self):
        self.tracker.add_task("no due", "medium")
        self.tracker.add_task("later", "high")
        self.tracker.add_task("sooner", "low")
        self.tracker.mark_task_status("2", "done")
        self.tracker.mark_task_status("3", "in-progress")
        self.tracker.set_due_date("2", "2027-01-05")
        self.tracker.set_due_date("3", "2026-12-30")

        self.assertEqual(list(self.tracker.sort_tasks("id").keys()), ["1", "2", "3"])
        self.assertEqual(list(self.tracker.sort_tasks("id", True).keys()), ["3", "2", "1"])
        self.assertEqual(list(self.tracker.sort_tasks("cat").keys()), ["1", "3", "2"])
        self.assertEqual(list(self.tracker.sort_tasks("prio").keys()), ["3", "1", "2"])
        self.assertEqual(list(self.tracker.sort_tasks("due", False).keys()), ["3", "2", "1"])
        self.assertEqual(list(self.tracker.sort_tasks("due", True).keys()), ["2", "3", "1"])

    def test_stats_delete_and_clear(self):
        with self.assertRaises(ValueError):
            self.tracker.get_tasks_stats()
        with self.assertRaises(ValueError):
            self.tracker.clear_all()

        self.tracker.add_task("task 1")
        self.tracker.add_task("task 2")
        self.tracker.mark_task_status("2", "done")

        stats = self.tracker.get_tasks_stats()
        self.assertEqual(stats["todo"], 1)
        self.assertEqual(stats["in_progress"], 0)
        self.assertEqual(stats["done"], 1)
        self.assertEqual(stats["total_tasks"], 2)
        self.assertEqual(stats["completion_rate"], 50.0)

        self.assertEqual(self.tracker.clear_all("done"), 1)
        self.assertEqual(list(self.tracker.tasks.keys()), ["1"])

        self.assertEqual(self.tracker.delete_task("1"), "1")
        self.assertEqual(self.tracker.tasks, {})

        self.tracker.add_task("task 3")
        self.assertEqual(self.tracker.clear_all(), 1)
        self.assertEqual(self.tracker.tasks, {})


class TestConsole(unittest.TestCase):
    def test_get_days_left_style(self):
        self.assertEqual(get_days_left_style("-"), cons.DAYS_LEFT_STYLES["none"])
        self.assertEqual(get_days_left_style("Overdue"), cons.DAYS_LEFT_STYLES["overdue"])
        self.assertEqual(get_days_left_style("Completed"), cons.DAYS_LEFT_STYLES["completed"])
        self.assertEqual(get_days_left_style("0"), cons.DAYS_LEFT_STYLES["urgent"])
        self.assertEqual(get_days_left_style("1"), cons.DAYS_LEFT_STYLES["urgent"])
        self.assertEqual(get_days_left_style("2"), cons.DAYS_LEFT_STYLES["soon"])
        self.assertEqual(get_days_left_style("3"), cons.DAYS_LEFT_STYLES["soon"])
        self.assertEqual(get_days_left_style("5"), cons.DAYS_LEFT_STYLES["normal"])

    @patch("console.console.console.print")
    def test_display_functions_run(self, mock_print):
        sample_tasks = {
            "1": {
                "task_description": "Test task",
                "status": "todo",
                "priority": "high",
                "created_at": "2026-12-27 10:00:00",
                "due_date": "2026-12-30",
            },
            "2": {
                "task_description": "Done task",
                "status": "done",
                "priority": "low",
                "created_at": "2026-12-27 09:00:00",
                "due_date": "2026-12-20",
            },
        }
        show_help()
        display_tasks({})
        display_tasks(sample_tasks)
        display_task_details(("1", sample_tasks["1"]))
        display_task_details(("2", sample_tasks["2"]))
        display_tasks_stats(
            {
                "todo": 1,
                "in_progress": 0,
                "done": 1,
                "total_tasks": 2,
                "completion_rate": 50.0,
            }
        )
        self.assertGreaterEqual(mock_print.call_count, 6)

    @patch("console.console.Tracker")
    @patch("console.console.console.print")
    def test_main_add_and_help_and_invalid(self, mock_print, mock_tracker_cls):
        mock_tracker = mock_tracker_cls.return_value

        with patch("console.console.argv", ["tracker", "-add", "Buy milk", "high"]):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 0)
            mock_tracker.add_task.assert_called_once_with("Buy milk", "high")

        with patch("console.console.argv", ["tracker", "-h"]):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 0)

        with patch("console.console.argv", ["tracker", "-unknown"]):
            with self.assertRaises(SystemExit) as cm:
                main()
                self.assertEqual(cm.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
