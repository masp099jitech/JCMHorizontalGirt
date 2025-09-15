from Designable.ProcessableMember import ProcessableMember
import Designable.Proxies as DP
from MemberBase import (
    MemberBase,
    RegisterMemberType,
    UseLastSavedMemberOnAdd,
    deserializing_member_number
)
from sds2.utility.gadget_protocol_member import GadgetMember
from JiTechAPI.Bounding import LocateMembers
import Transform3D as t3d
from . import process
from . import state
from . import edit
import math
import point
import FloatComparison
from Point3D import Point3D
from JiTechAPI.locator import LocatorSampleLocator
import JiTechAPI.BasisTesting as BT
import Transform3D as x3d
from Line3D import Line3D 
from Point3D import Point3D
import Locator
import param
from member import Member
from dialog.dimension import DimensionStyled
import model
import member
from job import Job
from shape import Shape
import cProfile


#This file contains any functions that are considered either core backend or could need to be called by components hung on the member

MemberBase_getstate = MemberBase.__getstate__
MemberBase_setstate = MemberBase.__setstate__

class JCMHorizontalGirt(GadgetMember, ProcessableMember):
    RegisteredDescription = 'JCMHorizontalGirt'  # there doesn't seem to be an enforced tie to PLUGIN Description
    UserStr = 'JCMHorizontalGirt'  # shows up in the edit screen by default
    PiecemarkPrefix = 'P_'

    member_piecemark = property(
        MemberBase.GetPiecemark,
        MemberBase.SetPiecemark)
    grade = property(
        MemberBase.GetGradeName,
        MemberBase.SetGrade)
    #section_size = property(
    #    MemberBase.GetSectionSize,
    #    MemberBase.SetSectionSize)

    def HasGrade(self):
        return True

    @classmethod
    def Factory(cls,**kwargs):
        mem = cls(**kwargs)
        return mem

    def HasMaterialFileSectionSize(self):
        return False

    def GetSectionSize(self):
        return self.auto_sectionsize()
    
    def OnCopy(self):
        process.OnCopy(self)
        
    def __init__(self, *args, **kwargs):
        ProcessableMember.__init__(self)

        
    @classmethod
    def SetPiecemarkPrefix(Class, *args, **kwds):
        raise RuntimeError(
                "%s does not support MemberBase's internal"
                "piecemark prefix member variable" % Class.__name__
                )
    GetPiecemarkPrefix = SetPiecemarkPrefix
    __shape_cache = {}

    def ConnectingToWeb(self,pt1,pt2):
        from Transform3D import Transform3D
        from shape import Shape
        from Line3D import Line3D
        from Plane3D import Plane3D
        from math import isnan
        
        s = Shape(self.section_size)
        if s.mtrl_type in ['HSS','Tube'] and self.centered in ['No']:
            if self.SideToStick in ['Long']:
                ref_xform = ((0.0, 0.0, 1.0, 0.0), (0.0, 1.0, 0.0, 0.0), (-1.0, 0.0, 0.0, 0.0), (5505.031877580389, -3259.687438382682, 4290.539391064919, 1.0))
                T = Transform3D(Point3D(ref_xform[0][0:3]), Point3D(ref_xform[1][0:3]), Point3D(ref_xform[2][0:3]), Point3D(ref_xform[3][0:3]))
            else:
                ref_xform = ((0.0, 0.0, 1.0, 0.0), (1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (5508.031877580389, -3255.687438382682, 4290.539391064919, 1.0))

        T = Transform3D(Point3D(ref_xform[0][0:3]), Point3D(ref_xform[1][0:3]), Point3D(ref_xform[2][0:3]), Point3D(ref_xform[3][0:3]))
        T = self.TransformT()
        calling_member_line = Line3D(Point3D(pt1),Point3D(pt2))
        self_member_plane = Plane3D(Point3D(pt1),Point3D(pt1+T.GetBasisVectorY()*100.0),Point3D(pt1+T.GetBasisVectorX()*100.0))
        result = self_member_plane.Intersection(calling_member_line)
        return isnan(result.x) or isnan(result.y) or isnan(result.z)

    def ParallelDepth(self,pt1,pt2):
        s = Shape(self.section_size)
        if self.ConnectingToWeb(pt1,pt2):
            return s.short_depth
        else:
            return s.depth

    def PerpendicularDepth(self,pt1,pt2):
        s = Shape(self.section_size)
        if self.ConnectingToWeb(pt1,pt2):
            return s.depth
        else:
            return s.short_depth



    def string_to_float(self,input_str):
        from fractions import Fraction
        input_str = input_str.replace(' in','')
        input_str = input_str.replace('in','')
        try:
            # Directly convert if it's a simple number
            return float(input_str)
        except ValueError:
            pass

        try:
            # Check for mixed fraction (e.g., "1 1/2")
            if ' ' in input_str:
                whole, frac = input_str.split()
                return float(whole) + float(Fraction(frac))
            else:
                # Otherwise, it's a fraction (e.g., "1/2")
                return float(Fraction(input_str))
        except (ValueError, ZeroDivisionError) as e:
            raise ValueError("Invalid input format. Please enter a number, fraction, or mixed fraction.") from e


    def auto_sectionsize(self):
        from param import dim_print
        return getattr(self,'section_size')


    def Piecemark(self, slot):
        return '%s%s' % (self.PiecemarkPrefix, slot)

    #needed in edit
    @classmethod
    def ShapesForChooseMtrl(Class):
        return None

    @staticmethod
    def ImportEndConnectionClass():
        from JCMHorizontalGirtEnd.JCMHorizontalGirtEndConnection import JCMHorizontalGirtEndConnection
        return JCMHorizontalGirtEndConnection

    def __getstate__(self):
        state = self.__dict__.copy()
        if 'profiler' in state:
            del state['profiler']
        return (
            0,
            {
                k:v for k, v in state.items()
                if k not in ['_sds2_gadget_protocol_Pourstop_member','profiler']
            },
            MemberBase_getstate(self)
        )

    def __setstate__(self, xxx_todo_changeme):
        (version, state, member_state) = xxx_todo_changeme
        mn = deserializing_member_number()
        converted = False

        MemberBase_setstate(self, member_state)
        #self.__dict__ = state
        self.__dict__.update(state)
        self.profiler = None

    @classmethod
    def UseJustInTimeDesign(Class):
        return False

    def CreateCustomMultiEditableUI(self, model, gadget_factory):
        return edit.CreateCustomMultiEditableUI(self, model, gadget_factory)

    @staticmethod
    def MainMaterialUsageDescription():
        return 'JCMHorizontalGirt Main'

    @property
    def restrictive_model_comp_gui(self):
        return 'Restrictive' if self.restrictive_model_comp else 'Legacy'

    @restrictive_model_comp_gui.setter
    def restrictive_model_comp_gui(self, restrictive_model_comp_gui):
        self.restrictive_model_comp = (restrictive_model_comp_gui == 'Restrictive')

    @property
    def abm_length_choice_gui(self):
        return ('Point to Point' if self.use_abm_point_to_point else 'Standard ABM')

    @abm_length_choice_gui.setter
    def abm_length_choice_gui(self, abm_length_choice_gui):
        self.use_abm_point_to_point = abm_length_choice_gui == 'Point to Point'

    def auto_connection(self, end):
        if getattr(self,end+'_setback_type') == 'Input minus dimension':
            return getattr(self,end+'_setback_input')
        else:
            return 0.5

    def auto_material_setback(self,end):
        if getattr(self,end+'_setback_type') in ['Input material setback',1]:
            setattr(self,end.lower()+'_setback', getattr(self,end+'_setback_input'))
            
        elif getattr(self,end+'_setback_type') in ['Connection setback',0]:
            if getattr(self,end+'_ClosurePlateType') in ['None'] and getattr(self,end+'_Connection') not in ['End Plate']:
                setattr(self,end.lower()+'_setback', self.getMinusDimFromComp(end)+getattr(self,end+'_setback_input'))
            else:
                setattr(self,end.lower()+'_setback', self.getMinusDimFromComp(end)+getattr(self,end+'_setback_input') + self.auto_if_capped(end))
        elif getattr(self, end+'_Connection') in ['Erection Plate']:
            setattr(self,end.lower()+'_setback', self.getMinusDimFromComp(end) + 1/8.)
            setattr(self,end+'_setback_input', self.getMinusDimFromComp(end) + 1/8.)
        else:
            if getattr(self,end+'_ClosurePlateType') in ['None'] and getattr(self,end+'_Connection') not in ['End Plate']:
                setattr(self,end.lower()+'_setback', self.getMinusDimFromComp(end)+0.5)
                setattr(self,end+'_setback_input', self.getMinusDimFromComp(end)+0.5)
            else:
                setattr(self,end.lower()+'_setback', self.getMinusDimFromComp(end) + self.auto_if_capped(end))
                setattr(self,end+'_setback_input',  self.getMinusDimFromComp(end) + self.auto_if_capped(end))
        return getattr(self,end.lower()+'_setback')

        
    def auto_if_capped(self,end):
        if getattr(self,end+'_ClosurePlateType') in ['Capped']:
            return getattr(self,end+'_ClosurePlThickness')
        elif getattr(self,end+'_Connection') in ['End Plate'] : 
            return getattr(self,end+'_EndPl_PlateThickness')
        else:
            return 0.0625

    def getMinusDimFromComp(self, end):
        from Component import GetComponentsOnMember
        comps = GetComponentsOnMember(self.member_number)
        end_comp = None
        for c in comps:
            if c.description in [end+' End JCM']:
                end_comp = c
                return c.auto_minusdim() 
        if end_comp == None:
            return getattr(self,end+'_clearance_input')


    #def GetMainMaterialABM(self):
    #    rs = DP.RolledSection(
    #        Member=self.member_number,
    #        mtrl_is_main='Yes',
    #        SectionSize='L12x12x1',#self.auto_sectionsize(),
    #        )
    #    mtbase = rs.CreateMaterialAddInstanceFromProxy(True).BuiltinMaterialAddFeature()
    #    mtbase.MainMaterialNumber = 1
    #    return mtbase


    def Parallel(self, mn, a_mn, tolerance_uniform = True,tolerance_x = 0.15,tolerance_y = 0.15,tolerance_z = 0.15):
        ends1 = model.member(mn).ends
        ends2 = model.member(a_mn).ends

        p_dir = Point3D(*ends1[0].location) - Point3D(*ends1[1].location)
        b_dir = Point3D(*ends2[0].location) - Point3D(*ends2[1].location)
        
        prod = p_dir.Cross(b_dir)

        if tolerance_uniform:
            tolerance_x = tolerance_y = tolerance_z = tolerance_x

        return all((
            abs(prod.x) <= tolerance_x,
            abs(prod.y) <= tolerance_y,
            abs(prod.z) <= tolerance_z
        ))

    def _getCopy(self):
        return CopyFunction._getattributes(self)

    def AddByTwoPoints(self, left_end):
        self.left_location = left_end
        self.right_location = left_end

        p = point.PointLocate('Locate right end', point.Point(left_end))
        if p is None:
            pass
            return False

        self.right_location = Point3D(p)

        if left_end.EpsilonEquals(self.right_location, 0.0001):
            param.Warning('Must select different end points.')
            return self.AddByTwoPoints(left_end)
            
        #self.CorrectEnds()
        return True

    def AddByRepeat(self, left_end, left2right):
        self.left_location = left_end
        self.right_location = left_end + left2right
        return Locator.Button.REPEAT

    def Add(self):
        param.Units('inch')

        left2right = self.right_location - self.left_location
        self.left_location = self.right_location = Point3D()

        locator = Locator.Locator3D()
        if FloatComparison.feq(left2right.Length(), 0, 0.0001):
            locator.SetDefaults()
        else:
            locator.SetRepeatDefaults()
        locator.ReadPreferences( "CustomGirt" )

        p = Point3D()
        locator.SetPrompt('Locate left end')
        if locator.AcquireGlobalPoint(p):
            if locator.GetButton() == Locator.Button.REPEAT:
                return self.AddByRepeat(p, left2right)
            else:
                locator.SetAnchor(Point3D(p))
                return self.AddByTwoPoints(p)

        return Locator.Button.RETURN

    def DesignForMember(self, member_number):
        print('does this run')
        #self.profiler = cProfile.Profile()
        #self.profiler.enable()
        return process.DesignForMember(self, member_number)

    def CreateMaterial(self):
        return process.CreateMaterial(self)

    def ProcessFinal(self):
        return process.ProcessFinal(self)


    def CreateHoleMatch(self):
        process.CreateHoleMatch(self)

    def CreateHoleMatchOther(self,other):
        process.CreateHoleMatchOther(self,other)

    def MemberLenght(self):
        return self.left_location.Distance(self.right_location)

    def MaterialLenght(self):
        return self.left_location.Distance(self.right_location) - self.auto_material_setback('Left') - self.auto_material_setback('Right')

    def TransformT(self):
        RotMat = [
            math.degrees(self.rotation) + 180.0,
            0.0,
            0.0,
        ]    
        T = x3d.MemberTransform(Point3D(self.left_location),Point3D(self.right_location))
        T.RotateX(math.radians(RotMat[0]))
        T.RotateY(math.radians(RotMat[1]))
        T.RotateZ(math.radians(RotMat[2]))
        T = process.TransformT2(self,T)
        return T


    def IdentifyEndJCMVerticalGirts(self):
        arr = self.IdentifyEndJCMVerticalGirt()
        arr.extend(self.IdentifyEndJCMVerticalGirt(end_str='right'))
        return arr

    def IdentifyEndJCMVerticalGirt(self, end_str = 'left', length_of_bounding_box = 0.5):
        Box = self.HorizontalEndPoints(end_str)
        isacceptabletype = lambda m: getattr(model.member(m), 'custom_member_type') in ['JCMVerticalGirt']
        return [m for m in LocateMembers(Box[0], Box[1], 1.0) if (isacceptabletype(m))]

    def HorizontalEndPoints(self, end_str, length_of_bounding_box = 0.5):
        T = x3d.MemberTransform(self.left_location,self.right_location)
        return [getattr(self,end_str+'_location') 
                + (T.GetBasisVectorX()  * -length_of_bounding_box),
                getattr(self,end_str+'_location')
                + (T.GetBasisVectorX()  * length_of_bounding_box)]

    def MembersCurrentlyObserved(self):
        membersobserved = [self.member_number]
        membersobserved.extend(self.IdentifyEndJCMVerticalGirts())
        return membersobserved


state.add_properties(JCMHorizontalGirt)

RegisterMemberType(JCMHorizontalGirt, JCMHorizontalGirt.RegisteredDescription)

UseLastSavedMemberOnAdd(JCMHorizontalGirt.__name__, True)
