import bpy
import socket
import struct
from math import *
from mathutils import *

class ModalTimerOperator(bpy.types.Operator):
    """Operator which runs its self from a timer"""
    bl_idname = "wm.quadrotor"
    bl_label = "Quadrotor visualiser"

    _timer = None
    _s = None
    _obj = None
    _pay = None
    _scn = None
    _M0 = None
    _M1 = None
    _M2 = None
    _M3 = None
    _cam_list = [] 
    _cam_select = None
    _connected = None
    def modal(self, context, event):
        if event.type in {'RIGHTMOUSE', 'ESC'} or not self._connected:
            print("Stopping visualiser")
            self.cancel(context)
            self._s.close()
            return {'CANCELLED'}
        
        if event.type == 'RIGHT_ARROW':
            if event.value == 'PRESS':
                self._cam_select = (self._cam_select+1)%len(self._cam_list)
                bpy.context.view_layer.objects.active = self._cam_list[self._cam_select]
                #bpy.ops.view3d.object_as_camera()
                self.change_view_to_camera()
                bpy.context.view_layer.objects.active = self._obj
        if event.type == 'LEFT_ARROW':
            if event.value == 'PRESS':
                self._cam_select = (self._cam_select-1)
                if self._cam_select < 0:
                    self._cam_select = len(self._cam_list)-1
                bpy.context.view_layer.objects.active = self._cam_list[self._cam_select]
                #bpy.ops.view3d.object_as_camera()
                self.change_view_to_camera()
                bpy.context.view_layer.objects.active = self._obj
        
        if event.type == 'TIMER':
            try:
                max_rotor_w = 33.66
                self._s.sendall(b'Data')
                data = self._s.recv(4096)
                if(len(data) == 6):
                    self._connected = False
                else:
                    pos = Vector((struct.unpack('d',data[:8])[0],
                           struct.unpack('d',data[8:16])[0],
                           struct.unpack('d',data[16:24])[0]))
                    q   = Quaternion((struct.unpack('d',data[12:16])[0],
                           struct.unpack('d',data[32:40])[0],
                           struct.unpack('d',data[40:48])[0],
                           struct.unpack('d',data[48:56])[0]))
                    pwm = [struct.unpack('d',data[56:64])[0],
                           struct.unpack('d',data[64:72])[0],
                           struct.unpack('d',data[72:80])[0],
                           struct.unpack('d',data[80:88])[0]]
                           
                    self._obj.location = pos
                    self._obj.rotation_quaternion = q
                    self._obj.keyframe_insert(data_path="location", frame=self._scn.frame_current)
                    self._obj.keyframe_insert(data_path="rotation_quaternion", frame=self._scn.frame_current)
                    
                    self._M0.rotation_euler = (0,0,self._M0.rotation_euler.z + pwm[0]*max_rotor_w)
                    self._M0.keyframe_insert(data_path="rotation_euler", frame=self._scn.frame_current)
                    
                    self._M1.rotation_euler = (0,0,self._M1.rotation_euler.z + pwm[1]*max_rotor_w)
                    self._M1.keyframe_insert(data_path="rotation_euler", frame=self._scn.frame_current)
                    
                    self._M2.rotation_euler = (0,0,self._M2.rotation_euler.z - pwm[2]*max_rotor_w)
                    self._M2.keyframe_insert(data_path="rotation_euler", frame=self._scn.frame_current)
                    
                    self._M3.rotation_euler = (0,0,self._M3.rotation_euler.z - pwm[3]*max_rotor_w)
                    self._M3.keyframe_insert(data_path="rotation_euler", frame=self._scn.frame_current)
                    
                    self._scn.frame_current = self._scn.frame_current + 1
                    self._scn.frame_end = self._scn.frame_current
            except:
                print("Error! Stopping script")
                self.cancel(bpy.context)
                self._s.close()
                return {'CANCELLED'}
        return {'PASS_THROUGH'}

    def execute(self, context):
        print("NEW RUN")
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.04, window=context.window)
        wm.modal_handler_add(self)
        

        self._obj = bpy.data.objects['STEVAL_FRAME']
        self._obj.rotation_mode = 'QUATERNION'
        self._obj.animation_data_clear()
        self._M0 = bpy.data.objects['M2_Propeller']
        self._M0.animation_data_clear()
        self._M0.rotation_euler = (0,0,0)
        self._M1 = bpy.data.objects['M3_Propeller']
        self._M1.animation_data_clear()
        self._M1.rotation_euler = (0,0,0)
        self._M2 = bpy.data.objects['M4_Propeller']
        self._M2.animation_data_clear()
        self._M2.rotation_euler = (0,0,0)
        self._M3 = bpy.data.objects['M1_Propeller']
        self._M3.animation_data_clear()
        self._M3.rotation_euler = (0,0,0)
        
        self._cam_select = 0
        self._cam_list.append(bpy.data.objects['Cam1'])
        self._cam_list.append(bpy.data.objects['Cam2'])
        self._cam_list.append(bpy.data.objects['Cam3'])
        self._cam_list.append(bpy.data.objects['Cam4'])
        bpy.context.view_layer.objects.active = self._cam_list[self._cam_select]
        self.change_view_to_camera()
        
        self._scn = bpy.context.scene
        self._scn.frame_current = 1
        bpy.context.view_layer.objects.active = self._obj
        
        self._s = socket.socket(socket.AF_INET,socket.SOCK_STREAM,0)
        try:
            self._s.connect(('127.0.0.1',2400))
            self._connected = True
        except:
            print("Could not connect")
            self._connected = False
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        wm = context.window_manager
        wm.event_timer_remove(self._timer)
        
    def change_view_to_camera(self):
        for window in bpy.context.window_manager.windows:
            screen = window.screen
            for area in screen.areas:
                if area.type == 'VIEW_3D':
                    for region in area.regions:
                        if region.type == 'WINDOW':
                            with bpy.context.temp_override(window=window, area=area,region = region):
                                bpy.ops.view3d.object_as_camera()
                            break
                    break
        


def register():
    bpy.utils.register_class(ModalTimerOperator)


def unregister():
    bpy.utils.unregister_class(ModalTimerOperator)

if __name__ == "__main__":
    register()
    bpy.ops.wm.quadrotor()