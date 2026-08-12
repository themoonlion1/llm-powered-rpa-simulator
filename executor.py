import json
from apps import CalculatorWindow, NotepadWindow, FileManagerWindow, TrashWindow
import database


class Executor:
    def __init__(self,robot,vision,screen,open_windows):
        self.robot=robot;self.vision=vision;self.screen=screen;self.open_windows=open_windows
        self.plan=[];self.current_step=0;self.variables={};self.running=False;self.waiting=False
        self.last_status='Idle';self.last_error=''

    def start_plan(self,plan):
        if not plan:return
        self.plan=plan;self.current_step=0;self.variables={};self.running=True;self.waiting=False;self.last_status='Running';self.last_error='';self._next()

    def _log(self,status,details=''):
        if self.plan and 0<=self.current_step<len(self.plan):
            database.log_action(self.plan[self.current_step].get('action','unknown'),status,details or json.dumps(self.plan[self.current_step]))

    def _done(self,status='success',details=''):
        self._log(status,details);self.current_step+=1;self._next()

    def _active(self, cls):
        return next((w for w in reversed(self.open_windows) if isinstance(w,cls)),None)

    def _next(self):
        if self.current_step>=len(self.plan):
            self.running=False;self.last_status='Completed';print('Plan completed.');return
        a=self.plan[self.current_step];print(f'Executing step {self.current_step}: {a}')
        typ=a.get('action')
        if typ=='open':
            name=a.get('app','').title();pos=self.vision.locate_icon(self.screen,name,threshold=.72)
            if pos:self.robot.queue_action('move',pos);self.robot.queue_action('double_click',pos);self.robot.queue_action('wait',.35);self.waiting=True
            else:self._done('failed',f"Icon '{name}' not found")
        elif typ=='click_button':
            self.robot.queue_action('click_button',a.get('label',''));self.robot.queue_action('wait',.12);self.waiting=True
        elif typ=='type':
            text=str(a.get('text',''))
            try:text=text.format(**self.variables)
            except (KeyError,IndexError):pass
            self.robot.queue_action('type',text);self.waiting=True
        elif typ=='wait':self.robot.queue_action('wait',a.get('seconds',.3));self.waiting=True
        elif typ=='read_display':
            target=self._active(CalculatorWindow)
            if target:self.variables['display_text']=target.get_display_text();print('Read display:',self.variables['display_text']);self._done('success',f"display_text={self.variables['display_text']}")
            else:self._done('failed','Calculator not open')
        elif typ in {'create_file','create_folder','delete_selected','restore_selected','empty_trash','open_folder','go_up'}:
            target=self._active(TrashWindow if typ in {'restore_selected','empty_trash'} else FileManagerWindow)
            if target is None:self._done('failed','File Manager/Trash is not open');return
            try:
                if typ=='create_file': result=target.create_file(a.get('name','New File.txt'),a.get('text',''))
                elif typ=='create_folder': result=target.create_folder(a.get('name','New Folder'))
                elif typ=='delete_selected': result=target.delete_selected()
                elif typ=='restore_selected': result=target.restore_selected()
                elif typ=='empty_trash': result=target.empty_trash()
                elif typ=='open_folder': result=target.open_folder()
                else: result=target.go_up()
                if result is False:self._done('failed',target.status)
                else:self._done('success',target.status)
            except Exception as exc:self._done('failed',f'{typ}: {exc}')
        else:self._done('failed',f'Unknown action {typ}')

    def update(self):
        if self.running and self.waiting and not self.robot.has_tasks():
            self.waiting=False
            errors=self.robot.take_batch_errors()
            if errors:self.last_status='Failed';self.last_error='; '.join(errors);self._done('failed',self.last_error)
            else:self._done('success')
