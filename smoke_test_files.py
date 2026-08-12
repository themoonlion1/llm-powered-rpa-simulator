import os, shutil, tempfile
os.environ['SDL_VIDEODRIVER']='dummy'; os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
from apps import FileManagerWindow, TrashWindow
pygame.init(); pygame.display.set_mode((1024,768))
root=tempfile.mkdtemp(prefix='rpa_virtual_')
try:
    fm=FileManagerWindow(10,10,root=root)
    p=fm.create_file('Demo.txt','hello RPA')
    assert p.exists() and p.read_text(encoding='utf-8')=='hello RPA'
    fm.selected=p
    assert fm.delete_selected() is True
    trash=TrashWindow(10,10,root=root)
    item=trash.trash/'Demo.txt'; assert item.exists()
    trash.selected=item
    assert trash.restore_selected() is True
    assert (fm.root/'Demo.txt').exists()
    fm.selected=fm.root/'Demo.txt'; assert fm.delete_selected() is True
    trash.selected=trash.trash/'Demo.txt'; assert trash.empty_trash() is True
    assert not list(trash.trash.iterdir())
    print('FILE MANAGER/TRASH TESTS PASSED')
finally:
    shutil.rmtree(root,ignore_errors=True); pygame.quit()
