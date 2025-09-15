from Component import GetLiveComponentsOnMember
import sds2.obj as obj
from Designable.Proxies import MtrlCut
import model
from Point3D import Point3D
from Transform3D import Transform3D
import Transform3D as t3d
import JiTechAPI.BasisTesting as BT
from model import member
import sds2.iterators as si
model_error = obj.model.error
from param import NonBlockingWarning as NB
import Designable.Existing as DE
from . import cap_plates

end_str = {0:'left',
           1:'right'
           }

model_error = obj.model.error
obj_model = obj.model
obj_model_Beam = obj_model.Beam
obj_model_Column = obj_model.Column

def is_primary(self):
    p = get_primary(self)
    return self in (p, p.uuid)

def is_secondary(self):
    return not is_primary(self)

def OnCopy(self):
    pass
    

def findSharedConnectionMember(self):
	return None #find_pourstops_aabb( self) 

def OnCopy(self):
     self.lock_WebPlColMember = False

#Find the primary member in a shared connection. 
#Think vertical kicker double shear
def get_primary(self):
    shared_connection_member = findSharedConnectionMember(self)

    # If no shared member or the shared member has a higher number, return self
    if not shared_connection_member or shared_connection_member > self.member_number:
        return self

    # Check if shared member exists and get live components
    try:
        obj.m(shared_connection_member)
    except model_error:
        return self 

    # Filter components to match class and check for coincidence 
    live_cs = GetLiveComponentsOnMember(shared_connection_member)
    ref_point = self.ref_point_in_global

    cs = (c for c in live_cs if isinstance(c, self.__class__))
    def is_coincident(c):
        return ref_point.EpsilonEquals(c.ref_point_in_global, .01)  
    return next((c for c in cs if is_coincident(c)), self)

def MembersCurrentlyObserved(self):
    observed = []
    observed.append(self.member_number)
    observed.append(self.Shear_NSSuppMem)
    observed.append(self.Shear_FSSuppMem)
    v_girt = self.auto_EndConn_VGirt()
    if v_girt not in observed:
        observed.append(v_girt)
    
    return observed

def find_supporting_member(self, member_number = None):
    return []

def DesignForMember(self, mn):
    self.process = False
    cap_plates.AddCapPlate(self)
    add_mat = None

    if self.Connection in ['End Plate Plus Shear','End Plate']:
        from .end_plates import AddConnection
        add_mat = AddConnection(self)
    if self.Connection in ['End Plate Plus Shear','Shear']:
        from .shear_tabs import AddConnection
        AddConnection(self,add_mat)
    if self.Connection in ['Erection Plate']:
        self.auto_EndConn_Setbacks()
        from .erection_plates import AddConnection
        AddConnection(self)
    pass

def ProcessFinal(self):
    pass

def ProcessFinalOther(self, mn):
    pass




