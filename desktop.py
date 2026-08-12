import queue,sys,time,pygame
from pathlib import Path
import vision,database
from config import *
from apps import CalculatorWindow,NotepadWindow,FileManagerWindow,TrashWindow
from planner import generate_plan
from executor import Executor
from robot import Robot
from app import start_flask_in_thread

pygame.init();screen=pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT));pygame.display.set_caption('LLM RPA Simulator');clock=pygame.time.Clock();font=pygame.font.Font(None,24);small=pygame.font.Font(None,19);database.init_db()


def load(path,size):
    try:return pygame.transform.smoothscale(pygame.image.load(str(path)).convert_alpha(),size)
    except Exception as e: print('[assets]',e);return None

bg=load(BACKGROUND,(SCREEN_WIDTH,SCREEN_HEIGHT))
if bg is None:bg=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT));bg.fill((30,30,60))
icons=[]
for name,y in [('Calculator',60),('Notepad',185),('File Manager',310),('Trash',435)]:
    rect=pygame.Rect(42,y,72,72);icons.append({'name':name,'rect':rect,'image':load(ICON_FILES[name],(72,72))})

eye=vision.Vision()
# Build exact icon templates from the same visual assets/background used on screen.
temp=bg.copy()
for icon in icons:
    if icon['image']:temp.blit(icon['image'],icon['rect'])
    label=font.render(icon['name'],True,(255,255,255));temp.blit(label,label.get_rect(center=(icon['rect'].centerx,icon['rect'].bottom+15)))
shot=vision.capture_screen(temp)
for icon in icons:
    r=pygame.Rect(icon['rect'].x,icon['rect'].y,icon['rect'].w,icon['rect'].h+26);eye.register_icon(icon['name'],shot[r.y:r.bottom,r.x:r.right])
# Button templates use the real 55x62 calculator buttons.
for label in list('0123456789')+['+','-','*','/','=','C','.']:
    color=(225,105,105) if label in ('=','C') else (225,228,235)
    eye.register_button(label,vision.Vision.generate_button_template(label,55,62,color,font))

open_windows=[];robot=Robot(eye,screen,icons,open_windows);executor=Executor(robot,eye,screen,open_windows);commands=queue.Queue();start_flask_in_thread(commands)
command_mode=False;command_text='';input_box=pygame.Rect(190,SCREEN_HEIGHT-58,620,34);dragging=None;drag_offset=(0,0);last_icon=None;last_time=0


def focus(w):
    if w in open_windows:open_windows.remove(w);open_windows.append(w)


def manual_open(name):
    factories={
        'Calculator': lambda: CalculatorWindow(330,145),
        'Notepad': lambda: NotepadWindow(260,170),
        'File Manager': lambda: FileManagerWindow(220,145),
        'Trash': lambda: TrashWindow(250,180),
    }
    factory=factories.get(name)
    if factory:
        open_windows.append(factory())
        focus(open_windows[-1])

running=True
while running:
    dt=clock.tick(FPS)/1000
    try:
        task=commands.get_nowait();print('[web] task:',task);plan=generate_plan(task)
        if plan:executor.start_plan(plan)
    except queue.Empty:pass

    for e in pygame.event.get():
        if e.type==pygame.QUIT:running=False
        elif e.type==pygame.MOUSEBUTTONDOWN:
            if command_mode:continue
            mx,my=e.pos;handled=False
            for w in reversed(open_windows):
                try:
                    result=w.handle_click((mx,my))
                except Exception as exc:
                    print(f'[UI] {type(w).__name__} click error: {exc}')
                    try:
                        w.status = f'Error: {exc}'
                    except Exception:
                        pass
                    result='button'
                if result:
                    if result=='close':open_windows.remove(w)
                    else:focus(w);dragging=w if result=='title' else None;drag_offset=(mx-w.rect.x,my-w.rect.y)
                    handled=True;break
            if not handled:
                for icon in icons:
                    if icon['rect'].collidepoint((mx,my)):
                        now=pygame.time.get_ticks()
                        if last_icon==icon['name'] and now-last_time<420:manual_open(icon['name'])
                        last_icon,last_time=icon['name'],now;break
        elif e.type==pygame.MOUSEMOTION and dragging:
            nx,ny=e.pos;dx=nx-drag_offset[0]-dragging.rect.x;dy=ny-drag_offset[1]-dragging.rect.y;dragging.move(dx,dy)
        elif e.type==pygame.MOUSEBUTTONUP:dragging=None
        elif e.type==pygame.KEYDOWN:
            if command_mode:
                if e.key==pygame.K_ESCAPE:command_mode=False;command_text=''
                elif e.key==pygame.K_RETURN:
                    task=command_text.strip();command_mode=False;command_text=''
                    if task:
                        plan=generate_plan(task)
                        if plan:executor.start_plan(plan)
                elif e.key==pygame.K_BACKSPACE:command_text=command_text[:-1]
                elif e.unicode:command_text+=e.unicode
            elif e.key==pygame.K_RETURN:command_mode=True;command_text=''
            elif robot.active_window and isinstance(robot.active_window,NotepadWindow):
                if e.key==pygame.K_BACKSPACE:robot.active_window.backspace()
                elif e.unicode:robot.active_window.type_text(e.unicode)

    robot.update(dt);executor.update()
    screen.blit(bg,(0,0))
    # subtle desktop tint/labels
    overlay=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA);overlay.fill((5,10,25,30));screen.blit(overlay,(0,0))
    for icon in icons:
        if icon['image']:screen.blit(icon['image'],icon['rect'])
        label=font.render(icon['name'],True,(255,255,255));screen.blit(label,label.get_rect(center=(icon['rect'].centerx,icon['rect'].bottom+16)))
    for w in list(open_windows):
        try:
            w.draw(screen,font)
        except Exception as exc:
            print(f'[UI] {type(w).__name__} draw error: {exc}')
            try:
                w.status = f'Error: {exc}'
            except Exception:
                pass
    taskbar=pygame.Rect(0,SCREEN_HEIGHT-40,SCREEN_WIDTH,40);pygame.draw.rect(screen,(15,20,35),taskbar);screen.blit(small.render('LLM RPA Simulator  •  Enter: command  •  Web: http://127.0.0.1:5000',True,(205,215,235)),(16,12))
    if command_mode:
        shade=pygame.Surface((SCREEN_WIDTH,SCREEN_HEIGHT),pygame.SRCALPHA);shade.fill((0,0,0,145));screen.blit(shade,(0,0));pygame.draw.rect(screen,(250,250,252),input_box,border_radius=6);screen.blit(font.render(command_text+'|',True,(20,25,35)),(input_box.x+8,input_box.y+7));screen.blit(font.render('Describe an RPA task (Esc to cancel)',True,(255,255,255)),(input_box.x,input_box.y-28))
    cx,cy=map(int,robot.cursor_pos);pygame.draw.circle(screen,(255,70,70),(cx,cy),8);pygame.draw.circle(screen,(255,255,255),(cx,cy),9,1)
    pygame.display.flip()
pygame.quit();sys.exit()
