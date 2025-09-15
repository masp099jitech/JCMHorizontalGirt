import Component
import sds2.obj as obj
model_error = obj.model.error
import job
from materialfile import MaterialFile 
from os.path import join
import model
from bolt_utilities.bolt_utilities import avail_bolts_with_units
from . import process
from FloatComparison import fle, flt
from fab import Fabricator
import JiTechAPI.Lists as Lists
import math


'''
THIS MODULE IS : where the versioning is handled
SINCE THIS IS BEING HANDLED IN STATES THER SHOULDNT BE A PROBLEM EDITING THE PROPERTIES LIST AND MAINTAINING REVERSE COMPATIBILITY
BUT YOU SHOULD CONSIDER WHAT THE ADDITIONAL FUNCTIONS WILL DO TO PREVIOUSLY IMPLEMENTED VERSIONS
'''

#gets section size based on job material list. this is to avoid worrying about job units (imperial/ metric etc)
def SectionSize(ShapeType):
    path = join(join(job.RepositoryPath(), model.job_name),join('main','job_mtrl'))
    mfo = MaterialFile(path)
    section_sizes = [shape.section_size for shape in mfo if shape.mtrl_type in [ShapeType]]
    if len(section_sizes) > 0:
        return section_sizes[0]
    else:
        return ''

#CONVERT VALUES TO JOB DIMENSIONS
#ALL NUMERICAL PROPERTY DEFAULTS SHOULD GO THROUGH THIS
def default_job_dimension(inches):
    return round_inches_by_metric_steps(inches) if is_metric_fabricator() else inches

def default_from_avail_bolts():
    arr = avail_bolts_with_units()
    if '5/8' in arr:
        return arr[arr.index('5/8')]
    return arr[0]

def round_inches_by_metric_steps(inches, first_by=1., until=30., then_by=5.):
    to_mm = 25.4
    to_in = 1./to_mm
    return round_by_until_then_by(
            inches*to_mm,
            first_by,
            until,
            then_by
            ) * to_in

def is_metric_fabricator(fabricator=None):
    return (Fabricator()
            if fabricator is None else
            fabricator
            ).dim_units == 'Metric(mm)'

def round_by_until_then_by(x, by, until, then_by):
    difference = x - until
    return (round_closest(x, by)
            if fle(difference, 0.) else
            until + round_closest(difference, then_by)
            )

def round_closest(x, y):
    return round_down(x, y) if flt(x%y, y/2.) else round_up(x, y)

def round_up(x, y):
    return y * math.ceil(x/y)

def round_down(x, y):
    return y * math.floor(x/y)


#FUNCTIONS FOR FINDING END COMPONENTS AND READING FROM THEM
#NOT USED IN TEMPLATE BUT SEEMED USEFUL
def live_components(self):
    try:
        return Component.GetLiveComponentsOnMember(self.member_number)
    except:
        return []

def live_component_instances(self, Class):
    cs = self.live_components()
    return (c for c in cs if isinstance(c, Class))

def JCM_end_connections(self):
    try:
        return self.live_component_instances(self.ImportEndConnectionClass())
    except ImportError:
        return (_ for _ in [])

def left_end_connection(self):
    return next((c for c in self.JCM_end_connections() if c.End in ['Left']), None)
    
def right_end_connection(self):
    return next((c for c in self.JCM_end_connections() if not c.End in ['Left']), None)



def add_property(Class, attr, default):
    underlying_attr = '_' + attr
    _property = property(
            lambda self: getattr(self, underlying_attr, default),
            lambda self, rhs: setattr(self, underlying_attr, rhs),
            )
    setattr(Class, attr, _property)


def designed_JCM(self):
    orig_mcp = self.material_creation_phases
    designed = next(orig_mcp[0].__iter__(), None)
    try:
        le = obj.mo_le(self.member_number)
        is_marked_for_process = obj.is_end_marked_for_process(le)
    except model_error:
        is_marked_for_process = designed is None
    if is_marked_for_process:
        reset_and_design = self.Design
        reset_and_design()
        designed = next(self.material_creation_phases[0].__iter__(), None)
        self.material_creation_phases = orig_mcp
    if designed is None:
        standalone = self.cPickle_copy()
        standalone.left_location = self.left_location
        standalone.right_location = self.right_location
        standalone.rotation = self.rotation
        standalone.DesignForMember(self.member_number)
        designed = next(standalone.material_creation_phases[0].__iter__(), None)
    return designed


def add_properties(Class):
    #expose/use member_index_type fields where possible??
    add_property(Class,'section_size',SectionSize('Angle'))
    ##add_property(Class,'section_size',SectionSize('Angle'))
    add_property(Class,'process' , False)
    add_property(Class,'toe_dir' ,'In')
    add_property(Class,'centered','No')
    add_property(Class,'SideToStick','Long')
    add_property(Class,'Test' ,'')
    add_property(Class,'_finish_auto' , False)
    add_property(Class,'surface_finish' ,'Red Oxide')
    add_property(Class,'LLV' ,'VT.')
    add_property(Class,'Copy' , False)
    add_property(Class,'auto_rotation', True)
    add_property(Class,'left_setback', default_job_dimension(0.125))
    add_property(Class,'right_setback', default_job_dimension(0.125))
    add_property(Class,'Thickness',0.375)

    add_property(Class,'Right_setback_type','Automatic material setback')
    add_property(Class,'Left_setback_type','Automatic material setback')
    add_property(Class,'Left_ClosurePlThickness',0.25)
    add_property(Class,'Left_ClosurePlateType','None')
    add_property(Class,'Right_ClosurePlThickness',0.25)
    add_property(Class,'Right_ClosurePlateType','None')
    add_property(Class,'Right_lock_setback',False)
    add_property(Class,'Left_lock_setback',False)
    add_property(Class,'Right_minusDim',0.0)
    add_property(Class,'Left_minusDim',0.0)
    add_property(Class,'Right_lock_minusDim', False)
    add_property(Class,'Left_lock_minusDim', False)
    add_property(Class,'Right_is_primary', False)
    add_property(Class,'Left_is_primary', True)
    add_property(Class,'Left_shared_connection_setting','Primary')
    add_property(Class,'Left_lock_is_primary',False)
    add_property(Class,'Right_shared_connection_setting','Secondary')
    add_property(Class,'Right_lock_is_primary',False)
    #ENDPLATE PROPS
    add_property(Class,'Left_Connection','None')
    add_property(Class,'Left_EndPl_PlateThickness',0.25)
    add_property(Class,'Right_Connection','None')
    add_property(Class,'Right_EndPl_PlateThickness',0.25)
    #SETBACKS
    add_property(Class,'Left_setback_type',2)
    add_property(Class,'Left_setback_input',0.25)
    add_property(Class,'Left_clearance_type','Automatic minus dimension')
    add_property(Class,'Left_clearance_input',0.25)
    add_property(Class,'Right_setback_type','Automatic minus dimension')
    add_property(Class,'Right_setback_input',0.25)
    add_property(Class,'Right_clearance_type',2)
    add_property(Class,'Right_clearance_input',0.25)

    #left operations start here
    add_property(Class,'TopOperationTypeLeftEnd','None')
    add_property(Class,'TopLengthLeft',0.0)
    add_property(Class,'TopCopeLeft',0.0)
    add_property(Class,'TopCopeRadiusLeft', .5)
    add_property(Class,'TopWebLeft',0.0)
    add_property(Class,'TopLengthNSLeft',0.0)
    add_property(Class,'TopLengthFSLeft',0.0)
    add_property(Class,'TopFlangeWidthLeft',0.0)
    add_property(Class,'TopWidthLeft',0.0)
    add_property(Class,'TopGrooveAngleLeft', 0.0)
    add_property(Class,'TopReentRadiusLeft', 0.0)
    add_property(Class,'TopNotchOffsetLeft', 0.0)
    add_property(Class,'TopNotchRadiuseLeft', 0.0)
    add_property(Class,'BottomOperationTypeLeftEnd','None')
    add_property(Class,'BottomLengthLeft',0.0)
    add_property(Class,'BottomCopeLeft',0.0)
    add_property(Class,'BottomCopeRadiusLeft', .5)
    add_property(Class,'BottomWebLeft',0.0)
    add_property(Class,'BottomLengthNSLeft',0.0)
    add_property(Class,'BottomLengthFSLeft',0.0)
    add_property(Class,'BottomFlangeWidthLeft',0.0)
    add_property(Class,'BottomWidthLeft',0.0)
    add_property(Class,'BottomGrooveAngleLeft', 0.0)
    add_property(Class,'BottomReentRadiusLeft', 0.0)
    add_property(Class,'BottomNotchOffsetLeft', 0.0)
    add_property(Class,'BottomNotchRadiusLeft', 0.0)
    add_property(Class,'LeftEndCutAngle','Standard Cut')
    add_property(Class,'WebCutLeftEnd',0.0)
    add_property(Class,'FlangeCutLeftEnd',0.0)
    add_property(Class, 'CutTypeLeft', 'Standard cut')
    add_property(Class, 'WebCutAngleLeft', 0.0)
    add_property(Class, 'FlangeCutAngleLeft', 0.0)
    #Right operations start here
    add_property(Class,'TopOperationTypeRightEnd','None')
    add_property(Class,'TopLengthRight',0.0)
    add_property(Class,'TopCopeRight',0.0)
    add_property(Class,'TopCopeRadiusRight', .5)
    add_property(Class,'TopWebRight',0.0)
    add_property(Class,'TopLengthNSRight',0.0)
    add_property(Class,'TopLengthFSRight',0.0)
    add_property(Class,'TopFlangeWidthRight',0.0)
    add_property(Class,'TopWidthRight',0.0)
    add_property(Class,'TopGrooveAngleRight', 0.0)
    add_property(Class,'TopReentRadiusRight', 0.0)
    add_property(Class,'TopNotchOffsetRight', 0.0)
    add_property(Class,'TopNotchRadiusRight', 0.0)
    add_property(Class,'BottomOperationTypeRightEnd','None')
    add_property(Class,'BottomLengthRight',0.0)
    add_property(Class,'BottomCopeRight',0.0)
    add_property(Class,'BottomCopeRadiusRight', .5)
    add_property(Class,'BottomWebRight',0.0)
    add_property(Class,'BottomLengthNSRight',0.0)
    add_property(Class,'BottomLengthFSRight',0.0)
    add_property(Class,'BottomFlangeWidthRight',0.0)
    add_property(Class,'BottomWidthRight',0.0)
    add_property(Class,'BottomGrooveAngleRight', 0.0)
    add_property(Class,'BottomReentRadiusRight', 0.0)
    add_property(Class,'BottomNotchOffsetRight', 0.0)
    add_property(Class,'BottomNotchRadiusRight', 0.0)
    add_property(Class,'RightEndCutAngle','Standard Cut')
    add_property(Class,'WebCutRightEnd',0.0)
    add_property(Class,'FlangeCutRightEnd',0.0)
    add_property(Class, 'CutTypeRight', 'Standard Cut')
    add_property(Class, 'WebCutAngleRight', 0.0)
    add_property(Class, 'FlangeCutAngleRight', 0.0)
    add_property(Class, 'is_toe_in', False)  # expose/use member_index_type field??

   


    #auto_rotation??
    Class.ToeInOrOutSolids = property(lambda self: 'Out' if self.is_toe_in else 'In')
    Class.is_cfz = property(lambda self: self.material_file_shape().type() == 'Cold Formed Z')
    Class.designed_JCMPourstop = property(designed_JCM)
    Class.live_components = live_components
    Class.live_component_instances = live_component_instances
    Class.JCM_end_connections = JCM_end_connections
    Class.left_end_connection = property(left_end_connection)
    Class.right_end_connection = property(right_end_connection)
    #Class.find_auto_rotation = process.find_auto_rotation
    return Class
