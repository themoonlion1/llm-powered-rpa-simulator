import math
from apps import CalculatorWindow, NotepadWindow, FileManagerWindow, TrashWindow


class Robot:
    MOVE_SPEED=1000.0
    ARRIVE_EPSILON=4.0

    def __init__(self, vision, screen, icons, open_windows, start_pos=(25,25)):
        self.vision=vision; self.screen=screen; self.icons=icons; self.open_windows=open_windows
        self.cursor_pos=tuple(start_pos); self.cursor_visible=True
        self._queue=[]; self._current=None; self._move_target=None; self._timer=0
        self.active_window=None; self._errors=[]

    def queue_action(self, action_type, payload=None): self._queue.append((action_type,payload))
    def has_tasks(self): return self._current is not None or bool(self._queue)
    def take_batch_errors(self): e,self._errors=self._errors,[]; return e

    def update(self,dt):
        if self._current is None:
            if not self._queue:return
            self._current=self._queue.pop(0); self._start()
        kind,payload=self._current
        if kind in ('move','double_click','click_button'):
            if self._move_to(self._move_target,dt):
                if kind=='double_click': self._open_icon_at(self.cursor_pos)
                elif kind=='click_button': self._click_at(self.cursor_pos)
                self._current=None
        elif kind=='type':
            if self.active_window and hasattr(self.active_window,'type_text'): self.active_window.type_text(str(payload))
            else:self._error('No active text window.')
            self._current=None
        elif kind=='wait':
            self._timer-=dt
            if self._timer<=0:self._current=None
        else:self._error(f'Unknown robot action {kind}');self._current=None

    def _start(self):
        kind,payload=self._current
        if kind in ('move','double_click'): self._move_target=payload
        elif kind=='click_button':
            # Vision-first; fall back to application geometry so the simulator remains robust.
            pos=self.vision.locate_button(self.screen,payload,threshold=0.72)
            if pos is None:
                for w in reversed(self.open_windows):
                    if isinstance(w,CalculatorWindow): pos=w.get_button_center(payload); break
            self._move_target=pos
            if pos is None:self._error(f"Button '{payload}' not found.")
        elif kind=='wait':self._timer=float(payload or 0)

    def _move_to(self,target,dt):
        if target is None:self._current=None;return True
        cx,cy=self.cursor_pos; tx,ty=target; dx,dy=tx-cx,ty-cy; d=math.hypot(dx,dy)
        if d<=self.ARRIVE_EPSILON:self.cursor_pos=(tx,ty);return True
        step=self.MOVE_SPEED*dt
        if step>=d:self.cursor_pos=(tx,ty);return True
        self.cursor_pos=(cx+dx/d*step,cy+dy/d*step);return False

    def _open_icon_at(self,pos):
        for icon in self.icons:
            if icon['rect'].collidepoint(pos): self._open_app(icon['name']);return
        self._error(f'No desktop icon at {pos}.')

    def _open_app(self,name):
        # Lazy factories: only construct the requested window. This prevents
        # unrelated app constructor signatures from crashing an open action.
        factories={
            'Calculator': lambda: CalculatorWindow(330,145),
            'Notepad': lambda: NotepadWindow(260,170),
            'File Manager': lambda: FileManagerWindow(220,145),
            'Trash': lambda: TrashWindow(250,180),
        }
        factory=factories.get(name)
        if factory is None:
            self._error(f"Unknown app '{name}'.")
            return
        win=factory()
        self.open_windows.append(win)
        self.active_window=win

    def _click_at(self,pos):
        for win in reversed(self.open_windows):
            if win.rect.collidepoint(pos):
                result=win.handle_click(pos)
                if result=='close':
                    self.open_windows.remove(win)
                    self.active_window=self.open_windows[-1] if self.open_windows else None
                else:self.active_window=win;self._focus(win)
                return
        self._error(f'Nothing to click at {pos}.')

    def _focus(self,win):
        if win in self.open_windows:self.open_windows.remove(win);self.open_windows.append(win)
    def _error(self,msg): print('[Robot]',msg);self._errors.append(msg)
