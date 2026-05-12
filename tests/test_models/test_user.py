import pytest


def test_user_model_import():
    """Verify User model can be imported."""
    from db.user import User

    assert User.__tablename__ == "user"


def test_task_model_import():
    """Verify Task model can be imported."""
    from db.task import Task

    assert Task.__tablename__ == "task"


def test_tpl_model_import():
    """Verify Tpl model can be imported."""
    from db.tpl import Tpl

    assert Tpl.__tablename__ == "tpl"


def test_db_class_import():
    """Verify DB class can be imported and has all expected attributes."""
    from db import DB

    db = DB()
    assert hasattr(db, "user")
    assert hasattr(db, "task")
    assert hasattr(db, "tpl")
    assert hasattr(db, "tasklog")
    assert hasattr(db, "site")
