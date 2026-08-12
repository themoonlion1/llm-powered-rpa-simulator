import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
from apps import CalculatorWindow,NotepadWindow
from robot import Robot
from executor import Executor
import vision
pygame.init();screen=pygame.display.set_mode((1024,768));font=pygame.font.Font(None,24)
# Use a deterministic smoke environment. It tests the real Robot/Executor contract.
bg=(30,30,60);icons=[]
for name,y in [('Calculator',60),('Notepad',185),('File Manager',310),('Trash',435)]:icons.append({'name':name,'rect':pygame.Rect(42,y,72,72),'image':None,'color':(180,180,180)})
eye=vision.Vision();open_windows=[];robot=Robot(eye,screen,icons,open_windows);executor=Executor(robot,eye,screen,open_windows)
# Register fallback icon templates and calculator button templates.
for i in icons:
    s=pygame.Surface((72,98));s.fill(bg);pygame.draw.rect(s,(180,180,180),(0,0,72,72),border_radius=8);s.blit(font.render(i['name'],True,(255,255,255)),(2,78));eye.register_icon(i['name'],vision.capture_screen(s))
for label in list('0123456789')+['+','-','*','/','=','C','.']:
    color=(225,105,105) if label in ('=','C') else (225,228,235);eye.register_button(label,vision.Vision.generate_button_template(label,55,62,color,font))

def render():
    screen.fill(bg)
    for i in icons:pygame.draw.rect(screen,i['color'],i['rect'],border_radius=8);screen.blit(font.render(i['name'],True,(255,255,255)),(i['rect'].x,i['rect'].bottom+5))
    for w in open_windows:w.draw(screen,font)
    pygame.display.flip()

# Add the real icon template positions to make locate_icon deterministic in the dummy frame.
render()
plan=[{'action':'open','app':'calculator'},{'action':'click_button','label':'1'},{'action':'click_button','label':'2'},{'action':'click_button','label':'+'},{'action':'click_button','label':'7'},{'action':'click_button','label':'='},{'action':'read_display','app':'calculator'},{'action':'open','app':'notepad'},{'action':'type','text':'Result is {display_text}'}]
# The template matching is exact enough for icon open; execute frame loop.
for _ in range(3):render();robot.update(1/60);executor.update()
executor.start_plan(plan)
for _ in range(1500):
    render();robot.update(1/60);executor.update()
    if not executor.running and not robot.has_tasks():break
assert open_windows and any(isinstance(w,CalculatorWindow) for w in open_windows), 'Calculator did not open'
calc=next(w for w in open_windows if isinstance(w,CalculatorWindow));assert calc.get_display_text()=='19',f'Expected 19, got {calc.get_display_text()}'
notes=[w for w in open_windows if isinstance(w,NotepadWindow)];assert notes and notes[-1].text=='Result is 19',repr(notes[-1].text if notes else None)
print('ALL SMOKE TESTS PASSED')
pygame.quit()
