import ast
import operator as op
import os
import shutil
from pathlib import Path
import pygame
from pygame import Rect

_BINOPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv}
_UNARY = {ast.USub: op.neg, ast.UAdd: op.pos}


def _safe_eval(expr):
    def ev(node):
        if isinstance(node, ast.Expression): return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)): return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS: return _BINOPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY: return _UNARY[type(node.op)](ev(node.operand))
        raise ValueError('Unsupported expression')
    return ev(ast.parse(expr, mode='eval'))


class BaseWindow:
    TITLE_COLOR = (31, 42, 72)
    CLOSE_COLOR = (190, 60, 60)

    def __init__(self, x, y, width, height, title):
        self.rect = Rect(x, y, width, height)
        self.title = title
        self.close_btn = Rect(x + width - 28, y + 5, 22, 20)
        self.title_bar = Rect(x, y, width, 30)

    def draw_chrome(self, screen, font):
        pygame.draw.rect(screen, (242, 244, 248), self.rect, border_radius=8)
        pygame.draw.rect(screen, self.TITLE_COLOR, self.title_bar, border_radius=8)
        pygame.draw.rect(screen, self.TITLE_COLOR, (self.rect.x, self.rect.y + 15, self.rect.w, 15))
        screen.blit(font.render(self.title, True, (255,255,255)), (self.rect.x + 9, self.rect.y + 6))
        pygame.draw.rect(screen, self.CLOSE_COLOR, self.close_btn, border_radius=4)
        screen.blit(font.render('×', True, (255,255,255)), (self.close_btn.x + 5, self.close_btn.y - 1))

    def handle_chrome(self, pos):
        if self.close_btn.collidepoint(pos): return 'close'
        if self.title_bar.collidepoint(pos): return 'title'
        return None

    def move(self, dx, dy):
        self.rect.move_ip(dx, dy)
        self.close_btn.move_ip(dx, dy)
        self.title_bar.move_ip(dx, dy)


class CalculatorWindow(BaseWindow):
    def __init__(self, x=300, y=170):
        super().__init__(x, y, 280, 430, 'Calculator')
        self.display = ''
        self.result = ''
        self.buttons = []
        labels = [['7','8','9','/'], ['4','5','6','*'], ['1','2','3','-'], ['0','.','=','+']]
        bw, bh = 55, 62
        start_x, start_y = x + 14, y + 125
        for r, row in enumerate(labels):
            for c, label in enumerate(row):
                self.buttons.append({'label': label, 'rect': Rect(start_x+c*64, start_y+r*68, bw, bh)})
        self.buttons.append({'label':'C','rect':Rect(x+205,y+78,55,38)})

    def draw(self, screen, font):
        self.draw_chrome(screen, font)
        disp = Rect(self.rect.x+14, self.rect.y+45, self.rect.w-28, 60)
        pygame.draw.rect(screen, (255,255,255), disp, border_radius=5)
        pygame.draw.rect(screen, (120,130,145), disp, 1, border_radius=5)
        text = self.result or self.display or '0'
        surf = font.render(text[-28:], True, (20,25,35))
        screen.blit(surf, (disp.right-surf.get_width()-8, disp.centery-surf.get_height()//2))
        for b in self.buttons:
            active = b['label'] in ('C','=')
            color = (225,105,105) if active else (225,228,235)
            pygame.draw.rect(screen, color, b['rect'], border_radius=5)
            pygame.draw.rect(screen, (80,85,95), b['rect'], 1, border_radius=5)
            t = font.render(b['label'], True, (25,30,40))
            screen.blit(t, t.get_rect(center=b['rect'].center))

    def handle_click(self, pos):
        c = self.handle_chrome(pos)
        if c: return c
        for b in self.buttons:
            if b['rect'].collidepoint(pos):
                self.press(b['label']); return 'button'
        return None

    def press(self, label):
        if label == 'C': self.display, self.result = '', ''
        elif label == '=':
            try:
                self.result = str(_safe_eval(self.display.replace('×','*').replace('÷','/')))
                if self.result.endswith('.0'): self.result = self.result[:-2]
            except Exception: self.result = 'Error'
            self.display = ''
        else:
            self.result = ''
            self.display += label

    def get_button_center(self, label):
        for b in self.buttons:
            if b['label'] == label: return b['rect'].center
        return None

    def get_display_text(self): return self.result or self.display

    def move(self, dx, dy):
        super().move(dx,dy)
        for b in self.buttons: b['rect'].move_ip(dx,dy)


class NotepadWindow(BaseWindow):
    def __init__(self, x=290, y=180, text=''):
        super().__init__(x, y, 520, 350, 'Notepad')
        self.text = text
        self.save_btn = Rect(x+420, y+305, 80, 30)

    def draw(self, screen, font):
        self.draw_chrome(screen, font)
        area = Rect(self.rect.x+15, self.rect.y+45, self.rect.w-30, self.rect.h-90)
        pygame.draw.rect(screen, (255,255,255), area, border_radius=5)
        pygame.draw.rect(screen, (150,160,175), area, 1, border_radius=5)
        y = area.y+8
        for line in self.text.split('\n'):
            screen.blit(font.render(line[:80], True, (20,25,30)), (area.x+8,y)); y += 22
            if y > area.bottom-20: break
        pygame.draw.rect(screen, (215,220,230), self.save_btn, border_radius=5)
        screen.blit(font.render('Save', True, (20,25,30)), (self.save_btn.x+22,self.save_btn.y+6))

    def handle_click(self,pos):
        c=self.handle_chrome(pos)
        if c:return c
        if self.save_btn.collidepoint(pos): return 'save'
        return None

    def type_text(self,text): self.text += text
    def backspace(self): self.text = self.text[:-1]
    def move(self,dx,dy): super().move(dx,dy); self.save_btn.move_ip(dx,dy)


class FileManagerWindow(BaseWindow):
    """A real, safe virtual filesystem UI. It never touches the user's real files."""
    def __init__(self, x=250, y=145, root=None):
        super().__init__(x,y,700,455,'File Manager')
        self.root = Path(root or Path(__file__).resolve().parent/'virtual_files')
        self.trash = self.root.parent/'Trash'
        self.root.mkdir(parents=True, exist_ok=True)
        self.trash.mkdir(parents=True, exist_ok=True)
        self._seed_demo_files()
        self.path = self.root
        self.selected = None
        self.preview = ''
        self.status = 'Ready'
        self._last_entry = None
        self._last_click_ms = 0

        y0 = y + 45
        self.up_btn = Rect(x+15,y0,62,30)
        self.new_folder_btn = Rect(x+85,y0,105,30)
        self.new_file_btn = Rect(x+195,y0,95,30)
        self.delete_btn = Rect(x+300,y0,78,30)
        self.list_rect = Rect(x+15,y+85,350,330)
        self.preview_rect = Rect(x+380,y+85,305,330)

    def _seed_demo_files(self):
        docs = self.root/'Documents'
        docs.mkdir(exist_ok=True)
        samples = {
            self.root/'Welcome.txt': 'Welcome to the LLM RPA Simulator virtual drive.\nThis file is safe to edit, delete and restore.',
            docs/'Project.txt': 'LLM-Powered Virtual RPA Agent\n\nThis is a demo document stored in the virtual filesystem.'
        }
        for path, text in samples.items():
            if not path.exists(): path.write_text(text, encoding='utf-8')

    def entries(self):
        return sorted(self.path.iterdir(), key=lambda p:(not p.is_dir(), p.name.lower()))

    def _row_rect(self, index):
        return Rect(self.list_rect.x+5, self.list_rect.y+5+index*27, self.list_rect.w-10, 25)

    def _relative_label(self):
        # Trash is beside virtual_files, so it is not a child of self.root.
        try:
            current = self.path.resolve()
            root = self.root.resolve()
            trash = self.trash.resolve()
            if current == root:
                return 'Virtual Drive'
            if current == trash:
                return 'Trash'
            return 'Virtual Drive / ' + current.relative_to(root).as_posix()
        except (ValueError, OSError):
            return self.path.name or 'Virtual Drive'

    def draw(self,screen,font):
        self.draw_chrome(screen,font)
        # Toolbar
        for rect,label in ((self.up_btn,'Up'),(self.new_folder_btn,'New Folder'),(self.new_file_btn,'New File'),(self.delete_btn,'Delete')):
            pygame.draw.rect(screen,(218,223,232),rect,border_radius=5)
            screen.blit(font.render(label,True,(30,35,45)),font.render(label,True,(30,35,45)).get_rect(center=rect.center))
        screen.blit(font.render(self._relative_label(),True,(45,50,60)),(self.rect.x+15,self.rect.y+78))

        pygame.draw.rect(screen,(255,255,255),self.list_rect,border_radius=5)
        pygame.draw.rect(screen,(155,165,180),self.list_rect,1,border_radius=5)
        for i,p in enumerate(self.entries()[:11]):
            row=self._row_rect(i)
            if self.selected == p: pygame.draw.rect(screen,(211,225,247),row,border_radius=4)
            icon='▣' if p.is_dir() else '▤'
            label=f'{icon}  {p.name}'
            screen.blit(font.render(label[:34],True,(35,40,50)),(row.x+7,row.y+3))

        pygame.draw.rect(screen,(255,255,255),self.preview_rect,border_radius=5)
        pygame.draw.rect(screen,(155,165,180),self.preview_rect,1,border_radius=5)
        screen.blit(font.render('Preview',True,(45,50,60)),(self.preview_rect.x+10,self.preview_rect.y+8))
        py=self.preview_rect.y+38
        for line in self.preview.split('\n')[:12]:
            screen.blit(font.render(line[:40],True,(55,60,70)),(self.preview_rect.x+10,py)); py+=22
        screen.blit(font.render(self.status[:95],True,(100,110,125)),(self.rect.x+15,self.rect.bottom-28))

    def _select_index(self,index):
        items=self.entries()
        if 0 <= index < len(items):
            self.selected=items[index]
            if self.selected.is_file():
                try:self.preview=self.selected.read_text(encoding='utf-8',errors='replace')
                except Exception:self.preview='Unable to preview this file.'
            else:self.preview=f'Folder\n{len(list(self.selected.iterdir()))} item(s)'
            self.status=f'Selected: {self.selected.name}'
            return True
        return False

    def _unique_destination(self, directory, name):
        directory = Path(directory)
        name = Path(str(name))
        # Keep callers safe even if a UI/LLM passes a plain string.
        # Reject path traversal and absolute paths: the virtual filesystem
        # must remain inside its intended directory.
        name = Path(name.name)
        dest=directory/name
        if not dest.exists(): return dest
        stem=name.stem; suffix=name.suffix
        n=2
        while True:
            candidate=directory/f'{stem} ({n}){suffix}'
            if not candidate.exists(): return candidate
            n+=1

    def _trash_selected(self):
        if not self.selected:
            self.status='Select a file or folder first'; return False
        if self.selected.resolve()==self.root.resolve(): return False
        dest=self._unique_destination(self.trash,self.selected.name)
        shutil.move(str(self.selected),str(dest))
        self.status=f'Moved to Trash: {dest.name}'
        self.selected=None; self.preview=''
        return True

    def create_folder(self,name='New Folder'):
        name=str(name).strip() or 'New Folder'
        p=self._unique_destination(self.path,Path(name)); p.mkdir(parents=False,exist_ok=False)
        self.status=f'Created folder: {p.name}'; return p

    def create_file(self,name='New File.txt',text=''):
        name=str(name).strip() or 'New File.txt'
        p=self._unique_destination(self.path,Path(name)); p.write_text(str(text),encoding='utf-8')
        self.status=f'Created file: {p.name}'; self.selected=p; self.preview=str(text); return p

    def delete_selected(self): return self._trash_selected()

    def restore_selected(self):
        if not self.selected:
            self.status='Select an item in Trash first'; return False
        if self.path != self.trash:
            self.status='Restore is available inside Trash'; return False
        dest=self._unique_destination(self.root,self.selected.name)
        shutil.move(str(self.selected),str(dest)); self.status=f'Restored: {dest.name}'; self.selected=None; self.preview=''; return True

    def empty_trash(self):
        count=0
        for p in list(self.trash.iterdir()):
            if p.is_dir(): shutil.rmtree(p)
            else: p.unlink()
            count+=1
        self.selected=None; self.preview=''; self.status=f'Trash emptied ({count} item(s))'; return True

    def open_folder(self):
        if self.selected and self.selected.is_dir():
            self.path=self.selected; self.selected=None; self.preview=''; self.status=f'Opened folder: {self.path.name}'; return True
        self.status='Select a folder first'; return False

    def go_up(self):
        if self.path != self.root:
            self.path=self.path.parent; self.selected=None; self.preview=''; self.status='Moved up one folder'; return True
        self.status='Already at Virtual Drive root'; return False

    def handle_click(self,pos):
        c=self.handle_chrome(pos)
        if c:return c
        now=pygame.time.get_ticks()
        if self.up_btn.collidepoint(pos): self.go_up(); return 'button'
        if self.new_folder_btn.collidepoint(pos): self.create_folder(); return 'button'
        if self.new_file_btn.collidepoint(pos): self.create_file(); return 'button'
        if self.delete_btn.collidepoint(pos): self.delete_selected(); return 'button'
        if self.list_rect.collidepoint(pos):
            index=(pos[1]-self.list_rect.y-5)//27
            items=self.entries()
            if 0<=index<len(items):
                target=items[index]
                if self._last_entry == target and now-self._last_click_ms < 420 and target.is_dir():
                    self.selected=target; self.open_folder()
                else:self._select_index(index)
                self._last_entry=target; self._last_click_ms=now
            return 'button'
        return None

    def move(self,dx,dy):
        super().move(dx,dy)
        for r in (self.up_btn,self.new_folder_btn,self.new_file_btn,self.delete_btn,self.list_rect,self.preview_rect): r.move_ip(dx,dy)


class TrashWindow(FileManagerWindow):
    def __init__(self,x=280,y=180,root=None):
        # FileManagerWindow already has its own fixed geometry; initialize it
        # with the supported signature, then resize/rebuild the Trash controls.
        super().__init__(x, y, root)
        self.rect = Rect(x, y, 650, 420)
        self.close_btn = Rect(x + 650 - 28, y + 5, 22, 20)
        self.title_bar = Rect(x, y, 650, 30)
        self.title='Trash'
        self.path=self.trash
        self.restore_btn=Rect(x+385,y+45,90,30)
        self.empty_btn=Rect(x+485,y+45,105,30)
        self.status='Trash is empty' if not list(self.entries()) else 'Select an item to restore'

    def draw(self,screen,font):
        super().draw(screen,font)
        for rect,label in ((self.restore_btn,'Restore'),(self.empty_btn,'Empty Trash')):
            pygame.draw.rect(screen,(218,223,232),rect,border_radius=5)
            surf=font.render(label,True,(30,35,45)); screen.blit(surf,surf.get_rect(center=rect.center))

    def handle_click(self,pos):
        c=self.handle_chrome(pos)
        if c:return c
        if self.restore_btn.collidepoint(pos): self.restore_selected(); return 'button'
        if self.empty_btn.collidepoint(pos): self.empty_trash(); return 'button'
        return super().handle_click(pos)

    def move(self,dx,dy):
        super().move(dx,dy); self.restore_btn.move_ip(dx,dy); self.empty_btn.move_ip(dx,dy)
