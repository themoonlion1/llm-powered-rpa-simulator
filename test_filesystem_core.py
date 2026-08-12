from pathlib import Path
import tempfile
from apps import FileManagerWindow, TrashWindow

with tempfile.TemporaryDirectory() as td:
    root=Path(td)/"virtual_files"
    fm=FileManagerWindow(0,0,root)
    p=fm.create_file("hello.txt","hello")
    assert p.exists() and p.read_text()=="hello"
    fm.selected=p
    assert fm.delete_selected()
    assert not p.exists()
    tw=TrashWindow(0,0,root)
    items=tw.entries(); assert any(x.name=="hello.txt" for x in items)
    tw.selected=next(x for x in items if x.name=="hello.txt")
    assert tw.restore_selected()
    assert (root/"hello.txt").exists()
    print("FILE MANAGER/TRASH CORE TEST PASSED")
