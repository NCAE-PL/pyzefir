import os
from pathlib import Path

import pytest

from pyzefir import ROOT_DIR
from pyzefir.utils.git_info_dumper import GitInfoDumper


@pytest.fixture
def git_info() -> GitInfoDumper:
    return GitInfoDumper(ROOT_DIR.parent.parent)


@pytest.mark.skip(reason="In case of no git, throws error.")
def test_dump_git_info(git_info: GitInfoDumper, tmp_path: Path) -> None:
    git_info.dump_git_info(tmp_path)
    file_path = tmp_path / "git_info.txt"
    assert file_path.exists()
    assert os.stat(file_path).st_size > 0


def test_invalid_repo_path(tmp_path: Path) -> None:
    git_info = GitInfoDumper(Path("invalid/path"))
    assert git_info.repo is None

    git_info.dump_git_info(tmp_path)
    file_path = tmp_path / "git_info.txt"
    assert not file_path.exists()
