#!/usr/bin/python3
import os, sys, time, fcntl
import subprocess as sp, re, gi
gi.require_version("Gtk","3.0")
from gi.repository import Gtk, GLib
matrix="Coordinate Transformation Matrix"
def x(*args):
    return sp.check_output(["xinput",*args],text=True,stderr=sp.STDOUT)
def receiver():
    ids=re.findall(r'Logitech USB Receiver Mouse\s+id=(\d+)',x('list','--short'))
    found=[]
    for i in ids:
        props=x("list-props",i)
        if re.search(r'Device Product ID \(\d+\):\s+1133, 50504\s',props):
            found.append((i,props))
    if len(found)!=1: raise ValueError()
    i,p=found[0]
    m=list(map(float,re.search(matrix+r' \(\d+\):([^\n]+)',p)[1].split(',')))
    if m!=[m[0],0,0,0,m[0],0,0,0,1]:raise ValueError()
    return i,m[0]
def apply_speed(v):
    i,old=receiver()
    if abs(old-v)>0.0001:
        x("set-prop",i,matrix,str(v),"0","0","0",str(v),"0","0","0","1")
    if abs(receiver()[1]-v)>0.0001:
        raise ValueError("Could not confirm speed")

if os.environ.get("XDG_SESSION_TYPE") != "x11":
    sys.exit("Requires X11")
if "--watch" in sys.argv:
    lock=open(os.path.join(os.environ["XDG_RUNTIME_DIR"],"lift-speed.lock"),"w")
    try:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit()
    # Linux assigns a fresh input number on reconnect, even if X reuses its ID.
    import glob
    last=None
    while True:
        devices=tuple(sorted(glob.glob("/sys/class/input/input*")))
        if devices!=last:
            try:
                time.sleep(0.7)
                i,v=receiver()
                node=re.search(r'Device Node .*?"(/dev/input/event[0-9]+)"',x("list-props",i))[1]
                identity=(i,os.stat(node).st_ctime_ns)
                if last is None or identity!=previous:
                    apply_speed(3)
                previous=identity
                last=devices
            except (ValueError,sp.CalledProcessError,OSError,TypeError):
                last=None
        time.sleep(2)
if "--apply" in sys.argv:
    apply_speed(3)
    sys.exit()

w=Gtk.Window(title="Lift speed")
w.connect("destroy",Gtk.main_quit)
w.set_position(Gtk.WindowPosition.CENTER)
w.set_border_width(26)
w.set_default_size(530,-1)
box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=16)
w.add(box)
def label():
    a=Gtk.Label(xalign=0)
    box.pack_start(a,False,False,0)
    return a
label().set_markup('<b>LOGITECH LIFT</b>   /   Pointer speed')
number=label()
s=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,0.5,5.5,0.05)
s.set_digits(2)
s.set_draw_value(False)
for v,t in [(1,"Original · 1×"),(3,"<b>G502 ≈ 3×</b>"),(5,"5×")]:
    s.add_mark(v,Gtk.PositionType.BOTTOM,t)
box.pack_start(s,False,False,0)
row=Gtk.Box(spacing=10,homogeneous=True)
box.pack_start(row,False,False,0)
status=label()
def display(v):
    number.set_markup(f'<span size="26000"><b>{v:.2f}×</b></span>    {v/3:.0%} of estimated G502 speed')
    status.set_text("Live changes · Login or reconnect restores 3×.")
def error():
    status.set_text("Couldn’t verify the Lift receiver. Reconnect it and reopen.")
def change(scale):
    v=round(scale.get_value(),2)
    try:
        apply_speed(v)
        display(v)
    except Exception:
        number.set_text("Speed unverified")
        error()
try:
    initial=receiver()[1]
    s.set_value(initial)
    display(initial)
    for name,v in [("Original",1),("G502 estimate",3),("Undo changes",initial)]:
        b=Gtk.Button(label=name)
        b.connect("clicked",lambda _,val=v:s.set_value(val))
        row.add(b)
    s.connect("value-changed",change)
except Exception:
    s.set_sensitive(False)
    error()
w.show_all()
w.present()
Gtk.main()
