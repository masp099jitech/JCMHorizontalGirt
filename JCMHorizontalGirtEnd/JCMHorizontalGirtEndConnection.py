#SDS2
import os
import model
import math
import member
import Component
import sds2.obj as obj
from sds2.obj import mb
from sds2.obj import mb_from_mn
from shape import Shape
from Point3D import Point3D
from Hash import Hash
from pickle import dumps
from sds2.utility.gadget_protocol import GadgetComponent
from Designable.ProcessableComponent import ProcessableComponent
from Component import PrepareComponentForMember as PrepComp
from Component import GetLiveComponentsOnMember
import Transform3D as t3d
import JiTechAPI.Lists as Lists
from param import NonBlockingWarning as NB
from shape import Shape
from param import dim
from FloatComparison import feq
##import itertools

#IN THIS PROJECT
from . import state
from . import modifies
from . import edit as EditorUI
from .end_connection import EndConnection

end_str = {0:'left',
           1:'right'
           }

Component_Component = Component.Component
Component_getstate = Component_Component.__getstate__
Component_setstate = Component_Component.__setstate__
model_error = obj.model.error

'''
def mts_with_usages(usages, member_universe = None):
    return filter(
        lambda mt: mt.usage in usages
        , materials(obj.all_ms() if member_universe is None else member_universe)
        )
'''

def checkForComponent(member_number, end):
    for c in GetLiveComponentsOnMember(member_number):
        if end+' End JCM' in c.description:
            if end in c.End:
                return True
    return False


class JCMHorizontalGirtEndConnection(EndConnection,GadgetComponent,ProcessableComponent):
    Name = 'JITECH JCMHorizontalGirtEndConnection'
    UserStr = Name
    MembersCurrentlyObserved = modifies.MembersCurrentlyObserved
    find_supporting_member = modifies.find_supporting_member
    primary = property(modifies.get_primary)
    is_primary = property(modifies.is_primary)
    is_secondary = property(modifies.is_secondary)

    def DesignForMember(self, mn):
        #self.profiler = cProfile.Profile()
        #self.profiler.enable()
        modifies.DesignForMember(self,mn)

    def ProcessFinal(self):
        modifies.ProcessFinal(self)
        #self.profiler.disable()
        #self.profiler.print_stats()

    ## This is important for multi editing the custom member
    def MultiCreateUIFoldID(self):
        return '%s.%s_%s' % (self.__class__.__module__,
                             self.__class__.__name__,
                             self.Endid)

    def OnCopy(self):
        modifies.OnCopy(self)

    def OnMemberCopy(self):
        modifies.OnCopy(self)

    def ToeIO(self):
        mb = obj.mb_from_mn(self.member_number) 
        if mb.toe_dir in ['Out']:
            return True
        else:
            return False
    '''
    The versioning functions for the component
    '''
    def __getstate__(self):
        state = self.__dict__.copy()
        if 'profiler' in state:
            del state['profiler']
        return (0, state, Component_getstate(self))

    def __setstate__(self, xxx_todo_changeme):
        (version, self_state, component_state) = xxx_todo_changeme
        Component_setstate(self, component_state)
        self.__dict__ = self_state
        #self.__dict__.update(state)
        #self.profiler = None

    def GetState(self):
        primary = self.primary
        h = Hash()
        h.Add(primary.ref_point)
        items = iter(primary.__dict__.items())
        vs = [(k,v) for (k, v) in items if k != '_material_creation_phases']  # important to keep k b/c dynamic nature of attributes
        return (h.GetResult(), dumps(vs))  # Q: does dumps work for a generator???

    def MemberMainMaterialXform(self):
        m = mb(self.member_number)
        T = m.TransformT()
        if self.End in ['Right']:
            T.Translate(Point3D(m.left_location.Distance(m.right_location),0.0,0.0))
        return T

    '''
    sets reference point relative to the top left
    Recieves: mn - member number
    '''
    def SetReferencePointForMemberUI(self, mn):
        ps_mem = mb_from_mn(mn)
        self.ref_point = ps_mem.HorizontalMtrlEndPoints(self.End)[0]
        return self.ref_point

    @classmethod
    def LiveComponentInstancesOnMemberIter(Class, member):
        cs = GetLiveComponentsOnMember(member)
        return (c for c in cs if isinstance(c, Class))

    @classmethod
    def LiveComponentInstancesOnMember(Class, member):
        return [c for c in Class.LiveComponentInstancesOnMemberIter(member)]
    '''
    adds the components to the member
    '''
    @classmethod
    def MissingComponentsForMember(Class, member_number):
        m = model.member(member_number)
        if m.custom_class_name in ['JCMHorizontalGirt']:    
            end_cs = Class.LiveComponentInstancesOnMember(member_number)
            n = len(end_cs)
            if n == 2:
                return []

            if n == 1:
                c0 = end_cs[0]
                missing = Class()
                c0_end = getattr(c0, '_End')
                if c0_end == 'Left':
                    setattr(missing, '_End', 'Right')
                else: ## we have a right end first
                    setattr(c0, '_End', 'Left')
                    setattr(missing, '_End', 'Right')
                return [missing]

            if n == 0:
                comps = []
                LPourstop = Class()
                LPourstop.End = 'Left'
                comps.append(LPourstop)
                RPourstop = Class()
                RPourstop.End = 'Right'
                comps.append(RPourstop)
                return comps
        return []

    def MainMtrlGen(self):
        mem = member.Member(self.member_number)
        if len(model.member(self.member_number).materials) > 0:
            return mem.main_mtrl()
        return None

    def MainMtrl(self):
        if len(model.member(self.member_number).materials) > 0:
            return self.MainMtrlGen().modelobject()
        return None
    
    def auto_ClosurePlHeight(self):
        if not self.lock_ClosurePlHeight:
            mb = obj.mb_from_mn(self.member_number)
            s = Shape(mb.section_size)
            if s.mtrl_type in ['Angle']:
                height = s.SL_depth if self.ClosurePlateType in ['Capped'] else s.SL_depth - s.thick
                setattr(self,'ClosurePlHeight',height)
            elif s.mtrl_type in ['Channel','Cold Formed Channel']:
                height = s.bf if self.ClosurePlateType in ['Capped'] else s.bf - (s.thick*2.0)
                setattr(self,'ClosurePlHeight',height)
            elif s.mtrl_type in ['Tube']:
                height = s.bf 
                setattr(self,'ClosurePlHeight',height)
            return self.ClosurePlHeight
        return self.ClosurePlHeight

    
    def auto_ClosurePlThickness(self):
        if not self.lock_ClosurePlThickness:
            setattr(self,'ClosurePlThickness',0.25)
            return self.ClosurePlThickness
        return self.ClosurePlThickness

    
    def auto_ClosurePlClip(self):
        if not self.lock_ClosurePlClip:
            result = 1.0
            mb = obj.mb_from_mn(self.member_number)
            s = Shape(mb.section_size)
            if s.mtrl_type in ['Tube']:
                R = (2 * s.thick) + s.thick
                result = R * (2 - math.sqrt(2))
            elif s.mtrl_type in ['Angle']:
                result = s.k if self.ClosurePlateType in ['Capped'] else (s.k*1.5) - s.thick
            setattr(self,'ClosurePlClip',result)
        return self.ClosurePlClip

    
    def auto_ClosurePlLength(self):
        if not self.lock_ClosurePlLength:
            mb = obj.mb_from_mn(self.member_number)
            s = Shape(mb.section_size)
            if s.mtrl_type in ['Angle']:
                length = s.LL_depth if self.ClosurePlateType in ['Capped'] else s.LL_depth - s.thick
                setattr(self,'ClosurePlLength',length)
            elif s.mtrl_type in ['Channel','Cold Formed Channel']:
                height = s.depth if self.ClosurePlateType in ['Capped'] else s.depth - s.thick
                setattr(self,'ClosurePlLength',height)
            elif s.mtrl_type in ['Tube']:
                height = s.depth 
                setattr(self,'ClosurePlLength',height)
        return self.ClosurePlLength

    def auto_EndPlRadius(self):
        from Designable.Proxies import Hole as HoleDP
        h = HoleDP()
        h.BoltDiameter = dim(self.EndPl_BoltDiameter)
        radius = float(h.CalculateHoleSize())/2.0
        return radius

    def calc_HolePattern_length(self, clearance = 1.5, side = 'NS'):
        return ((clearance - self.auto_EndPlRadius())*2.0) + (self.EndPl_HzHoleSpacing * (getattr(self,'EndPl_Columns'+side) - 1)) + self.auto_EndPl_slotLength()

    def auto_EndPl_WasherPlateLenght(self, side = 'NS'):
        if getattr(self, "lock_EndPl_WasherPlateLenght"):
            setattr(self, "lock_EndPl_WasherPlateLenght"+side,getattr(self, "lock_EndPl_WasherPlateLenght"))
            setattr(self, "EndPl_WasherPlateLenght"+side,getattr(self, "EndPl_WasherPlateLenght"))
        if side == 'FS':
            setattr(self, "lock_EndPl_WasherPlateLenght", False)

        if not getattr(self, "lock_EndPl_WasherPlateLenght"+side):
            width = self.calc_HolePattern_length(side = side)
            setattr(self, "EndPl_WasherPlateLenght"+ side, width)
        return getattr(self, "EndPl_WasherPlateLenght"+side)

    def calc_HolePattern_width(self, clearance = 1.5):
        return ((clearance)*2.0)+ (self.EndPl_VtHoleSpacing * (self.EndPl_Rows - 1))

    def auto_EndPl_WasherPlateWidth(self, side = 'NS'):
        if getattr(self, "lock_EndPl_WasherPlateWidth"):
            setattr(self, "lock_EndPl_WasherPlateWidth"+side,getattr(self, "EndPl_WasherPlateWidth"))
            setattr(self, "EndPl_WasherPlateWidth"+side,getattr(self, "EndPl_WasherPlateWidth"))
        if side == 'FS':
            setattr(self, "lock_EndPl_WasherPlateWidth", False)

        if not getattr(self, "lock_EndPl_WasherPlateWidth"+side):
            length = self.calc_HolePattern_width()
            setattr(self, "EndPl_WasherPlateWidth"+side , length)
        return getattr(self, "EndPl_WasherPlateWidth"+side)
    
    def auto_EndPl_WasherPlateThickness(self, side = 'NS'):
        if getattr(self, "lock_EndPl_WasherPlateThickness"):
            setattr(self, "lock_EndPl_WasherPlateThickness"+side,getattr(self, "EndPl_WasherPlateThickness"))
            setattr(self, "EndPl_WasherPlateThickness"+side,getattr(self, "EndPl_WasherPlateThickness"))
        if side == 'FS':
            setattr(self, "lock_EndPl_WasherPlateThickness", False)

        if not getattr(self, "lock_EndPl_WasherPlateThickness"+side):
            thick = 0.375
            setattr(self, "EndPl_WasherPlateThickness"+side , thick)
        return getattr(self, "EndPl_WasherPlateThickness"+side)

    def auto_shearRadius(self):
        from Designable.Proxies import Hole as HoleDP
        h = HoleDP()
        h.BoltDiameter = dim(self.Shear_BoltDiameter)
        radius = float(h.CalculateHoleSize())/2.0
        return radius

    def auto_Shear_WasherPlateLenght(self):
        if not self.lock_Shear_WasherPlateLenght:
            width = ((1.5 - self.auto_shearRadius())*2.0) + (self.Shear_HzHoleSpacing * (self.Shear_Columns - 1)) + self.auto_Shear_slotLength()
            self.Shear_WasherPlateLenght = width 
        return self.Shear_WasherPlateLenght

    def auto_Shear_WasherPlateWidth(self):
        if not self.lock_Shear_WasherPlateWidth:
            length = ((1.5)*2.0)+ (self.Shear_VtHoleSpacing * (self.Shear_Rows - 1))
            self.Shear_WasherPlateWidth = length
        return self.Shear_WasherPlateWidth

    def auto_Shear_WasherPlateThickness(self):
        if not self.lock_Shear_WasherPlateThickness:
            self.Shear_WasherPlateThickness = 0.375 
        return self.Shear_WasherPlateThickness

    def auto_EndPl_PlateWidth(self):
        #L&K = 1.25 + bf if < 1" else 1.5
        mb = obj.mb_from_mn(self.member_number)
        s = Shape(mb.section_size)
        if not self.lock_EndPl_GageNS:
            if s.mtrl_type in ['Tube']:
                if mb.SideToStick in ['Short']:
                    self.EndPl_GageNS = self.EndPl_HzEdgeDistNS + s.bf/2.0
                if mb.SideToStick in ['Long']:
                    self.EndPl_GageNS = self.EndPl_HzEdgeDistNS

        if not self.lock_EndPl_GageFS:
            if s.mtrl_type in ['Tube']:
                if mb.SideToStick in ['Short']:
                    self.EndPl_GageFS = self.EndPl_HzEdgeDistFS + s.bf/2.0
                if mb.SideToStick in ['Long']:
                    self.EndPl_GageFS = self.EndPl_HzEdgeDistFS + s.bf

        if not self.lock_EndPl_PlateWidthNS:
            self.EndPl_PlateWidthNS = self.EndPl_GageNS + self.EndPl_HzEdgeDistNS + ((self.EndPl_ColumnsNS - 1)*self.EndPl_HzHoleSpacing)

        if not self.lock_EndPl_PlateWidthFS:
            self.EndPl_PlateWidthFS = self.EndPl_GageFS + self.EndPl_HzEdgeDistFS + ((self.EndPl_ColumnsFS - 1)*self.EndPl_HzHoleSpacing)

        return self.EndPl_PlateWidthNS + self.EndPl_PlateWidthFS

    def auto_EndPl_slotLength(self):
        if not self.lock_EndPl_SlotLength and 'Short' in self.EndPl_HoleType:
            from Designable.Proxies import Hole
            h = Hole()
            h.HoleType = self.EndPl_HoleType
            h.BoltDiameter = dim(self.EndPl_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
            h.Diameter = h.CalculateHoleSize()
            self.EndPl_SlotLength = float(h.CalculateSlotLength())
        return self.EndPl_SlotLength

    def auto_minusdim(self):
        if self._clearance_type in ['Input minus dimension',1]:
            return  self._clearance_input
        elif  self._clearance_type in ['Field dimension',0]:
            supporting_offset = 0.0
            return supporting_offset +  self._clearance_input
        else:
            if self.Connection in ['Erection Plate']:
                self._clearance_input = (self.get_parallelDepthFromSuppMember()/2.0) + 1/8.0
            else:
                self._clearance_input = 0.0
            return self._clearance_input

    def auto_Shear_slotLength(self):
        if not self.lock_Shear_SlotLength and 'Short' in self.Shear_HoleType:
            from Designable.Proxies import Hole
            h = Hole()
            h.HoleType = self.Shear_HoleType
            h.BoltDiameter = dim(self.Shear_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
            h.Diameter = h.CalculateHoleSize()
            self.Shear_SlotLength = float(h.CalculateSlotLength())
        return self.Shear_SlotLength

    def auto_EndPl_slotRotation(self):
        if not self.lock_EndPl_SlotRotation:
            self.EndPl_SlotRotation = 90.0
        return self.EndPl_SlotRotation

    def auto_Shear_slotRotation(self):
        if not self.lock_Shear_SlotRotation:
            self.Shear_SlotRotation = 0.0
        return self.Shear_SlotRotation

    def auto_EndPl_PlateDepth(self):
        if not self.lock_EndPl_PlateDepth:
            self.EndPl_PlateDepth = float(self.EndPl_VtEdgeDistance) + float(self.EndPl_BottomEdgeDistance) + (float(self.EndPl_VtHoleSpacing) * (float(self.EndPl_Rows) - 1))
        return self.EndPl_PlateDepth

    def auto_EndPl_PlateThickness(self):
        if not self.lock_EndPl_PlateThickness:
            self.EndPl_PlateThickness = 0.25
        return self.EndPl_PlateThickness


    def Thickness(self):
        mb = obj.mb_from_mn(self.member_number)
        s = Shape(mb.section_size)
        return s.thick

    def auto_CornerClearance(self):
        result = 1.0
        mb = obj.mb_from_mn(self.member_number)
        s = Shape(mb.section_size)
        if s.mtrl_type in ['Tube']:
            R = (2 * s.thick) + s.thick
            result = R * (2 - math.sqrt(2))
        elif s.mtrl_type in ['Angle']:
            result = s.k #if self.ClosurePlateType in ['Capped'] else (s.k*1.5) - s.thick
        return result

    def end_ops_dict(self):
        end_ops = {}
        for face in ['Top','Bottom']:
            face_dict = {}
            ops = [
                face+'OperationType_End_str',
                face+'Length_',
                face+'Cope_',
                face+'CopeRadius_',
                face+'Web_',
                face+'LengthNS_',
                face+'LengthFS_',
                face+'Width_',
                face+'ReentRadius_',
                face+'GrooveAngle_',
                face+'NotchOffset_',
                face+'NotchRadius_'
                ]
            
            for attr in ops:
                face_dict[attr] = getattr(self, attr)

            if self.TopOperationType_End_str in ['Notch top', 'Notch near side']:
                face_dict['TopLength_'] = self.auto_TopNotchLength()
                face_dict['TopWidth_'] = self.auto_TopNotchWidth()
                face_dict['TopNotchRadius_'] = self.auto_TopNotchRadius()
            if self.BottomOperationType_End_str in ['Notch bottom', 'Notch far side']:
                face_dict['BottomLength_'] = self.auto_BottomNotchLength()
                face_dict['BottomWidth_'] = self.auto_BottomNotchWidth()
                face_dict['BottomNotchRadius_'] = self.auto_BottomNotchRadius()

            end_ops[face] = face_dict
            
        return end_ops

    def auto_EndConn_VGirt(self):
        if not self.lock_EndConn_Member:
            mb = obj.mb_from_mn(self.member_number)
            end_vgirt = mb.IdentifyEndJCMVerticalGirt(end_str[self.Endid])

            if len(end_vgirt) == 0:
                setattr(self, 'EndConn_Member', 0)
            else:
                setattr(self, 'EndConn_Member', end_vgirt[0])
                
        return self.EndConn_Member

    def get_parallelDepthFromSuppMember(self):
        v_girt = self.auto_EndConn_VGirt()
        para_depth = 0.0
        if v_girt != 0:
            m = obj.mb_from_mn(self.member_number)

            if model.member(v_girt).custom_member_type == 'JCMVerticalGirt':
                mb = obj.mb_from_mn(v_girt)

                to_web = mb.ConnectingToWeb(m.left_location, m.right_location)

                para_depth = mb.ParallelDepth(m.left_location, m.right_location)
        return para_depth
        
    def auto_EndConn_Setbacks(self):
        v_girt = self.auto_EndConn_VGirt()

        if v_girt != 0:
            if model.member(v_girt).custom_member_type == 'JCMVerticalGirt':
                setattr(self, 'SuppMem_Thickness', self.get_parallelDepthFromSuppMember()/2.0)

        return self.SuppMem_Thickness
    '''
    Takes in uder input
    Recieves: mn - member number
    '''
    def Add(self, mn):
        PrepComp(self, mn)
        self.Default()
        self.ResetMaterialCreationPhases()
        self.ref_point = obj.pt(0., 0., 0.)
        return self.SetReferencePointForMemberUI(mn)

    def Default(self):
        m = model.member(self.member_number)

    def CreateCustomMultiEditableUI(self, this_model, gadget_factory):
        return EditorUI.CreateCustomMultiEditableUI(self, this_model, gadget_factory)

#-----------------------------------------------------------------erection plate auto functions
    def auto_EndPreps(self):
        mb = obj.mb_from_mn(self.member_number)
        sh = Shape(mb.section_size)

        if sh.mtrl_type == 'Tube' and self.Connection == 'Erection Plate':
            if mb.SideToStick == 'Long' and mb.rotation == 0.0:
                if not self.lock_BottomOperationType_End:
                    setattr(self, 'BottomOperationType_End_str', 'Notch bottom')
                if not self.lock_BottomLength_:
                    setattr(self, 'BottomLength_', self.ErectionPlate_Width)
                if not self.lock_BottomWidth_:
                    setattr(self, 'BottomWidth_', self.ErectionPlate_Thick)
                if not self.lock_BottomNotchRadius_:
                    setattr(self, 'BottomNotchRadius_', self.BottomWidth_/2.0)
            elif mb.SideToStick == 'Short' and mb.rotation == 0.0:
                if not self.lock_TopOperationType_End:
                    setattr(self, 'TopOperationType_End_str', 'Notch top')
                if not self.lock_TopLength_:
                    setattr(self, 'TopLength_', self.ErectionPlate_Width)
                if not self.lock_TopWidth_:
                    setattr(self, 'TopWidth_', self.ErectionPlate_Thick)
                if not self.lock_TopNotchRadius_:
                    setattr(self, 'TopNotchRadius_', self.TopWidth_/2.0)  

    def auto_TopNotchWidth(self):
        if not self.lock_TopWidth_:
            setattr(self, 'TopWidth_', self.ErectionPlate_Thick + (self.auto_ErectionPlate_WidClr() * 2.0))
            return self.TopWidth_
        return self.TopWidth_

    def auto_BottomNotchWidth(self):
        if not self.lock_BottomWidth_:
            setattr(self, 'BottomWidth_', self.ErectionPlate_Thick + (self.auto_ErectionPlate_WidClr() * 2.0))
            return self.BottomWidth_
        return self.BottomWidth_

    def auto_TopNotchLength(self):
        if not self.lock_TopLength_:
            overlap_with_plate = (self.auto_EndConn_Setbacks() + self.ErectionPlate_Width) - self.main_material_setback
            setattr(self, 'TopLength_', overlap_with_plate + self.auto_ErectionPlate_LenClr())
            return self.TopLength_
        return self.TopLength_

    def auto_BottomNotchLength(self):
        if not self.lock_BottomLength_:
            overlap_with_plate = (self.auto_EndConn_Setbacks() + self.ErectionPlate_Width) - self.main_material_setback
            setattr(self, 'BottomLength_', overlap_with_plate + self.auto_ErectionPlate_LenClr())
            return self.BottomLength_
        return self.BottomLength_ 

    def auto_TopNotchRadius(self):
        if not self.lock_TopNotchRadius_:
            setattr(self, 'TopNotchRadius_', (self.TopWidth_/2.0))
        return self.TopNotchRadius_

    def auto_BottomNotchRadius(self):
        if not self.lock_BottomNotchRadius_:
            setattr(self, 'BottomNotchRadius_', (self.BottomWidth_/2.0))
        return self.BottomNotchRadius_

    def auto_ErectionPlate_Height(self):
        mb = obj.mb_from_mn(self.member_number)
        sh = Shape(mb.section_size)
        ll_depth = sh.LL_depth
        sl_depth = sh.SL_depth

        if mb.SideToStick in ['Short']:
            depth = sl_depth
        else:
            depth = ll_depth
        
        pl_len = depth - sh.thick
        if getattr(self, 'ErectionPlate_ExtFlush') == 'Extended':
            extend_dim = getattr(self, 'ErectionPlate_Extend')
        else:
            extend_dim = 0.0
            
        if not self.lock_ErectionPlate_Height:
            setattr(self, 'ErectionPlate_Height', pl_len + extend_dim)
            return self.ErectionPlate_Height
        return self.ErectionPlate_Height

    def auto_ErectionPlate_LenClr(self):
        if not self.lock_ErectionPlate_LenClr:
            self.ErectionPlate_LenClr = 0.5
        return self.ErectionPlate_LenClr

    def auto_ErectionPlate_WidClr(self):
        if not self.lock_ErectionPlate_WidClr:
            self.ErectionPlate_WidClr = 1/16.0
        return self.ErectionPlate_WidClr
#----------------------------------------------------------------------erection plate auto functions

state.add_properties(JCMHorizontalGirtEndConnection)
