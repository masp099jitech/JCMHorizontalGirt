import math
from Designable.ProcessableMember import ProcessableMember
import Designable.Proxies as DP
from FloatComparison import feq
from MemberBase import IsMemberActive
import Transform3D as x3d
from Designable.Proxies import RolledSection
import point
import sds2.obj as obj
from sds2.iterators import holes_m
import shape
import view
import JiTechAPI.BasisTesting as BT
from JiTechAPI.Lists import customcolors
from Point3D import Point3D
import model
from Component import GetLiveComponentsOnMember
from shape import Shape

import param


'''
THIS MODULE IS : MEANT TO CONTAIN ALL THE DIFFERENT MEMBER STATES
where the actual material is added
'''

def is_zero(x, accy=.0001):
    return feq(x, 0., accy)

#auto rotates member, DISCONNECTED.
def find_auto_rotation(self):
    numbers = []
    for c in self.JCMGirt_connections():
        try:
            _last_supportING_beam = c._last_supportING_beam
        except AttributeError:
            c.Modifies()
            _last_supportING_beam = c._last_supportING_beam
        numbers.append(_last_supportING_beam)
    active_member_numbers = (x for x in numbers if IsMemberActive(x))
    supportING = next(active_member_numbers, None)
    if not supportING:
        self.rotation = 0.
        return 0.
    l2r = self.right_location - self.left_location
    is_zero_vector = all(is_zero(x) for x in obj.xyz(l2r))
    if is_zero_vector:
        self.rotation = 0.
        return 0.
    supportED_x = l2r.Unit()
    supportING_to_global = x3d.Transform3D(supportING)
    supportING_y = supportING_to_global.GetBasisVectorY()
    supportED_z = supportED_x.Cross(supportING_y)
    is_zero_vector = all(is_zero(x) for x in obj.xyz(supportED_z))
    if is_zero_vector:
        self.rotation = 0.
        return 0.
    supportED_y = supportED_z.Cross(supportED_x)
    is_zero_vector = all(is_zero(x) for x in obj.xyz(supportED_y))
    if is_zero_vector:
        self.rotation = 0.
        return 0.
    zero_rotation_in_global = x3d.MemberTransform(supportED_x)
    in_local = zero_rotation_in_global.Inverse()
    local_y = in_local.TransformVector(obj.pt(supportED_y))
    radians = math.atan2(local_y.z, local_y.y)
    rotation = round(radians, 4)
    self.rotation = rotation
    return rotation


def Modifies(self):
    return [self.member_number]

def getEndPrepsFromComp(self, end):
    from Component import GetComponentsOnMember
    comps = GetLiveComponentsOnMember(self.member_number)
    for c in comps:
        if c.description in [end+' End JCM']:
            c.auto_EndPreps()
            return c.end_ops_dict()
    return {}

def prep_ends( self, mtrl ):

    ep_L = getEndPrepsFromComp(self, "Left")
    ep_R = getEndPrepsFromComp(self, "Right")

    TopL = ep_L['Top']
    BtmL = ep_L['Bottom']

    TopR = ep_R['Top']
    BtmR = ep_R['Bottom']


    #### TOP Left ####
    mtrl.TopOperationTypeLeftEnd = TopL['TopOperationType_End_str']

    if mtrl.TopOperationTypeLeftEnd in ["None","Clip flange"]:
        pass

    elif mtrl.TopOperationTypeLeftEnd == "Cope plain":
        mtrl.TopLengthLeft = TopL['TopLength_']
        mtrl.TopCopeLeft = TopL['TopCope_']
        mtrl.TopCopeRadiusLeft = TopL['TopCopeRadius_']

    elif mtrl.TopOperationTypeLeftEnd == "Cope shop weld":
        mtrl.TopLengthLeft = TopL['TopLength_']
        mtrl.TopCopeLeft = TopL['TopCope_']
        mtrl.top_sec_width_left = TopL['TopReentRadius_']
        mtrl.TopGrooveAngleLeft = TopL['TopGrooveAngle_']
        
    elif mtrl.TopOperationTypeLeftEnd == "Cope field weld":
        mtrl.TopLengthLeft = TopL['TopLength_']
        mtrl.TopCopeLeft = TopL['TopCope_']
        mtrl.top_sec_width_left = TopL['TopReentRadius_']
        mtrl.TopGrooveAngleLeft = TopL['TopGrooveAngle_']

    elif mtrl.TopOperationTypeLeftEnd == "Notch top":
        mtrl.TopOperationTypeLeftEnd = model.NotchFlange
        mtrl.TopLengthLeft = TopL['TopLength_']
        mtrl.TopWidthLeft = TopL['TopWidth_']
        mtrl.TopFEMAClipLeft = TopL['TopNotchRadius_']

    elif mtrl.TopOperationTypeLeftEnd == "Cope shop weld":
        mtrl.TopWebLeft = TopL['TopWeb_']

    elif mtrl.TopOperationTypeLeftEnd == "Cut flange width":
        mtrl.TopLengthFSLeft = TopL['TopLengthFS_']
        mtrl.TopLengthNSLeft = TopL['TopLengthNS_']
        mtrl.TopFlangeWidthLeft = TopL['TopFlangeWidth_']

    elif mtrl.TopOperationTypeLeftEnd == "Cut flange flush":
        mtrl.TopLengthFSLeft = TopL['TopLengthFS_']
        mtrl.TopLengthNSLeft = TopL['TopLengthNS_']
        
    elif mtrl.TopOperationTypeLeftEnd == "Notch near side":
        mtrl.TopOperationTypeLeftEnd = model.NotchWeb
        mtrl.TopLengthLeft = TopL['TopLength_']
        mtrl.TopWidthLeft = TopL['TopWidth_']
        mtrl.TopFEMAClipLeft = TopL['TopNotchRadius_']
    
    ####

    #### BOTTOM Left ####
    mtrl.BottomOperationTypeLeftEnd = BtmL['BottomOperationType_End_str']

    if mtrl.BottomOperationTypeLeftEnd in ["None","Clip flange"]:
        pass

    elif mtrl.BottomOperationTypeLeftEnd == "Cope plain":
        mtrl.BottomLengthLeft = BtmL['BottomLength_']
        mtrl.BottomCopeLeft = BtmL['BottomCope_']
        mtrl.BottomCopeRadiusLeft = BtmL['BottomCopeRadius_']

    elif mtrl.BottomOperationTypeLeftEnd == "Cope shop weld":
        mtrl.BottomLengthLeft = BtmL['BottomLength_']
        mtrl.BottomCopeLeft = BtmL['BottomCope_']
        mtrl.bottom_sec_width_left = BtmL['BottomReentRadius_']
        mtrl.BottomGrooveAngleLeft = BtmL['BottomGrooveAngle_']
        
    elif mtrl.BottomOperationTypeLeftEnd == "Cope field weld":
        mtrl.BottomLengthLeft = BtmL['BottomLength_']
        mtrl.BottomCopeLeft = BtmL['BottomCope_']
        mtrl.bottom_sec_width_left = BtmL['BottomReentRadius_']
        mtrl.BottomGrooveAngleLeft = BtmL['BottomGrooveAngle_']
        
    elif mtrl.BottomOperationTypeLeftEnd == "Notch bottom":
        mtrl.BottomOperationTypeLeftEnd = model.NotchFlange
        mtrl.BottomLengthLeft = BtmL['BottomLength_']
        mtrl.BottomWidthLeft = BtmL['BottomWidth_']
        mtrl.BottomFEMAClipLeft = BtmL['BottomNotchRadius_']

    elif mtrl.BottomOperationTypeLeftEnd == "Cope shop weld":
        mtrl.BottomWebLeft = BtmL['BottomWeb_']

    elif mtrl.BottomOperationTypeLeftEnd == "Cut flange width":
        mtrl.BottomLengthFSLeft = BtmL['BottomLengthFS_']
        mtrl.BottomLengthNSLeft = BtmL['BottomLengthNS_']
        mtrl.BottomFlangeWidthLeft = BtmL['BottomFlangeWidth_']

    elif mtrl.BottomOperationTypeLeftEnd == "Cut flange flush":
        mtrl.BottomLengthFSLeft = BtmL['BottomLengthFS_']
        mtrl.BottomLengthNSLeft = BtmL['BottomLengthNS_']

    elif mtrl.BottomOperationTypeLeftEnd == "Notch far side":
        mtrl.BottomOperationTypeLeftEnd = model.NotchWeb
        mtrl.BottomLengthLeft = BtmL['BottomLength_']
        mtrl.BottomWidthLeft = BtmL['BottomWidth_']
        mtrl.BottomFEMAClipLeft = BtmL['BottomNotchRadius_']

    ####

    #### TOP Right ####
    mtrl.TopOperationTypeRightEnd = TopR['TopOperationType_End_str']

    if mtrl.TopOperationTypeRightEnd in ["None","Clip flange"]:
        pass

    elif mtrl.TopOperationTypeRightEnd == "Cope plain":
        mtrl.TopLengthRight = TopR['TopLength_']
        mtrl.TopCopeRight = TopR['TopCope_']
        mtrl.TopCopeRadiusRight = TopR['TopCopeRadius_']

    elif mtrl.TopOperationTypeRightEnd == "Cope shop weld":
        mtrl.TopLengthRight = TopR['TopLength_']
        mtrl.TopCopeRight = TopR['TopCope_']
        mtrl.top_sec_width_right = TopR['TopReentRadius_']
        mtrl.TopGrooveAngleRight = TopR['TopGrooveAngle_']
        
    elif mtrl.TopOperationTypeRightEnd == "Cope field weld":
        mtrl.TopLengthRight = TopR['TopLength_']
        mtrl.TopCopeRight = TopR['TopCope_']
        mtrl.top_sec_width_right = TopR['BottomReentRadius_']
        mtrl.TopGrooveAngleRight = TopR['BottomGrooveAngle_']

    elif mtrl.TopOperationTypeRightEnd == "Notch top":
        mtrl.TopOperationTypeRightEnd = model.NotchFlange
        mtrl.TopLengthRight = TopR['TopLength_']
        mtrl.TopWidthRight = TopR['TopWidth_']
        mtrl.TopFEMAClipRight = TopR['TopNotchRadius_']
        

    elif mtrl.TopOperationTypeRightEnd == "Cope shop weld":
        mtrl.TopWebRight = TopR['TopWeb_']

    elif mtrl.TopOperationTypeRightEnd == "Cut flange width":
        mtrl.TopLengthFSRight = TopR['TopLengthFS_']
        mtrl.TopLengthNSRight = TopR['TopLengthNS_']
        mtrl.TopFlangeWidthRight = TopR['TopFlangeWidth_']

    elif mtrl.TopOperationTypeRightEnd == "Cut flange flush":
        mtrl.TopLengthFSRight = TopR['TopLengthFS_']
        mtrl.TopLengthNSRight = TopR['TopLengthNS_']

    elif mtrl.TopOperationTypeRightEnd == "Notch near side":
        mtrl.TopOperationTypeRightEnd = model.NotchWeb
        mtrl.TopLengthRight = TopR['TopLength_']
        mtrl.TopWidthRight = TopR['TopWidth_']
        mtrl.TopFEMAClipRight = TopR['TopNotchRadius_']
    
    #### BOTTOM Right ####   
    mtrl.BottomOperationTypeRightEnd = BtmR['BottomOperationType_End_str']

    if mtrl.BottomOperationTypeRightEnd in ["None","Clip flange"]:
        pass
    elif mtrl.BottomOperationTypeRightEnd == "Cope plain":
        mtrl.BottomLengthRight = BtmR['BottomLength_']
        mtrl.BottomCopeRight = BtmR['BottomCope_']
        mtrl.BottomCopeRadiusRight = BtmR['BottomCopeRadius_']

    elif mtrl.BottomOperationTypeRightEnd == "Cope shop weld":
        mtrl.BottomLengthRight = BtmR['BottomLength_']
        mtrl.BottomCopeRight = BtmR['BottomCope_']
        mtrl.bottom_sec_width_right = BtmR['BottomReentRadius_']
        mtrl.BottomGrooveAngleRight = BtmR['BottomGrooveAngle_']
        
    elif mtrl.BottomOperationTypeRightEnd == "Cope field weld":
        mtrl.BottomLengthRight = BtmR['BottomLength_']
        mtrl.BottomCopeRight = BtmR['BottomCope_']
        mtrl.bottom_sec_width_right = BtmR['BottomReentRadius_']
        mtrl.BottomGrooveAngleRight = BtmR['BottomGrooveAngle_']

    elif mtrl.BottomOperationTypeRightEnd == "Notch bottom":
        mtrl.BottomOperationTypeRightEnd = model.NotchFlange
        mtrl.BottomLengthRight = BtmR['BottomLength_']
        mtrl.BottomWidthRight = BtmR['BottomWidth_']
        mtrl.BottomFEMAClipRight = BtmR['BottomNotchRadius_']

    elif mtrl.BottomOperationTypeRightEnd == "Cope shop weld":
        mtrl.BottomWebRight = BtmR['BottomWeb_']

    elif mtrl.BottomOperationTypeRightEnd == "Cut flange width":
        mtrl.BottomLengthFSRight = BtmR['BottomLengthFS_']
        mtrl.BottomLengthNSRight = BtmR['BottomLengthNS_']
        mtrl.BottomFlangeWidthRight = BtmR['BottomFlangeWidth_']

    elif mtrl.BottomOperationTypeRightEnd == "Cut flange flush":
        mtrl.BottomLengthFSRight = BtmR['BottomLengthFS_']
        mtrl.BottomLengthNSRight = BtmR['BottomLengthNS_']
        
    elif mtrl.BottomOperationTypeRightEnd == "Notch far side":
        mtrl.BottomOperationTypeRightEnd = model.NotchWeb
        mtrl.BottomLengthRight = BtmR['BottomLength_']
        mtrl.BottomWidthRight = BtmR['BottomWidth_']
        mtrl.BottomFEMAClipRight = BtmR['BottomNotchRadius_']
        
    #### LEFT END PREPS ####
    mtrl.end_cut_left = self.CutTypeLeft
    mtrl.web_cut_angle_left = self.WebCutAngleLeft
    mtrl.flange_cut_left = self.FlangeCutAngleLeft

    mtrl.end_cut_right = self.CutTypeRight
    mtrl.web_cut_angle_right = self.WebCutAngleRight
    mtrl.flange_cut_right = self.FlangeCutAngleRight

    return mtrl

def MainMtrl(self):
    R = RolledSection(
        Member = self.member_number,
        WorkpointSlopeDistance = self.left_location.Distance(self.right_location),
        MaterialGrade = self.grade,
        ToeInOrOut = self.toe_dir,
        SectionSize = self.section_size,
        IsLongLegVerticalMaterial = 'VT.' if self.LLV in ['HZ.'] else 'HZ.',
        Point1 = Point3D(self.left_location),
        MaterialSetbackRightEnd = self.auto_material_setback('Right'),
        MaterialSetbackLeftEnd = self.auto_material_setback('Left'), 
        Centered = self.centered,
        Point2 = Point3D(self.right_location),
        mtrl_is_main = 'Yes',
    )
    
    R = prep_ends(self, R)
    R.MaterialColor3d = customcolors['girtv']
    R.SetTransform(self.TransformT())
    R.Add()
    return R

def calculateShiftsForStickTo(self):
    s = Shape(self.section_size)
    if s.mtrl_type in ['HSS','Tube'] and self.centered in ['No']:
        if self.SideToStick in ['Long']:
            return [0.0,0.0,0.0]
        else:
            half_width = s.bf/2.0
            half_depth = s.depth/2.0
            return [0.0,half_width, half_depth]
    elif s.mtrl_type in ['Angle'] and self.centered in ['Yes']:
        if self.SideToStick in ['Short']:
            return [0.0,0.0,0.0]
        else:
            half_LL = s.LL_depth/2.0
            half_SL = s.SL_depth/2.0
            if self.toe_dir in ['In']:
                return [0.0,-half_SL,-half_LL]
            else:
                return [0.0,-half_SL,half_LL]
    return [0.0,0.0,0.0]

def CreateMaterial(self):
    self.auto_sectionsize()
    self.auto_material_setback('Left')
    self.auto_material_setback('Right')
    #self.getEndValuesFromComponents('Left')
    #self.getEndValuesFromComponents('Right')
    self.process = False
    main = MainMtrl(self)
   
    return True

def DesignForMember(self, member_number):
    pass

def Design(self):
    pass

def CreateMaterialOther(self,other):
    pass

def CreateHoleMatch(self):
    pass

def CreateHoleMatchOther(self,other):
    pass

def CreateDependentMaterial(self):
    pass

def CreateDependentMaterialOther(self,other):
    pass

def CreateViews(self):
    pass 

def ProcessFinal(self):
    ProcessableMember.ProcessFinal(self)
    ##JCMGirt_shape = shape.Shape(self.section_size)


def ProcessFinalOther(self,other):
    pass

def TransformT2(self, T):
    TransMat = calculateShiftsForStickTo(self)
    T = x3d.Transform3D(T.GetBasisVectorX(),T.GetBasisVectorY(),T.GetBasisVectorZ(),T.t)
    T.Translate(Point3D(TransMat[0],TransMat[1],TransMat[2]))
    #BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
    #BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorY(), 5.0, 0.5, color = (0,255,0)).Add()
    #BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorZ(), 5.0, 0.5, color = (0,0,255)).Add()
    return T





