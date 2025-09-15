from Component import GetLiveComponentsOnMember
import sds2.obj as obj
from Designable.Proxies import MtrlCut
from Designable.Proxies import Weld
from Designable.Proxies import RectPlate
from Designable.Proxies import Hole as HoleDP
from Designable.Proxies import Bolt as BoltDP
import model
from shape import Shape
from Point3D import Point3D
from Transform3D import Transform3D, MemberTransform
import Transform3D as x3d
from JiTechAPI.Lists import customcolors
import JiTechAPI.BasisTesting as BT
import Designable.Existing as DE
from member import Member
import Layout3D 
import JiTechAPI.BasisTesting as BT
from param import dim
import math
from point import Point
import Designable.Proxies as Proxies

weld_add = Proxies

end_str = {0:'left',
           1:'right'
           }

end_str_up = {0:'Left',
              1:'Right'
              }

def getMin(self):
	mb = obj.mb_from_mn(self.member_number)
	minus = self.auto_minusdim()
	stbk = mb.auto_material_setback(end_str_up[self.Endid])

	return mb, minus, stbk

def AddConnection(self, add_mat=None):
        ep = ErectionPlateMaterial(self)
        addLayoutWeld(self, ep)

def ErectionPlateMaterial(self):
        mb, minus, stbk = getMin(self)
        supp_mem = self.auto_EndConn_VGirt()
        if supp_mem == 0:
                supp_mem = self.member_number
        self.pt = Point3D(model.member(self.member_number).ends[self.Endid].location)
        self.T = Transform3D(BT.Mem_X(self,self.member_number) ,BT.Mem_Y(self,self.member_number),BT.Mem_Z(self,self.member_number),self.pt)
        
        rp = RectPlate()
        rp.Member = supp_mem
        rp.Point1 = self.pt
        rp.Point2 = self.pt + (self.T.GetBasisVectorX() * self.ErectionPlate_Width)
        rp.MaterialGrade = self.ErectionPlate_Grade
        rp.Width =  self.auto_ErectionPlate_Height()
        rp.Thickness =  self.ErectionPlate_Thick
        rp.MaterialOriginPoint =  "Center"
        rp.MaterialType =  "Plate"
        rp.WorkpointSlopeDistance = rp.Point1.Distance(rp.Point2)
        rp.MaterialColor3d = customcolors['component']
        TransMat, RotMat = TransformBasedOnWebOrFlange(self)
        T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
        rp.SetTransform(T)
        rp.Add()
        return rp

def LayoutPoints(self, T, mb, minus, stbk):
        s = Shape(mb.section_size)
        pairs = []
        j = 1 if self.End in ['Right'] else -1
        pt = Point3D(T.t)

        pairs = []
        pairs.append((Point3D(pt) + (T.GetBasisVectorZ() * self.ErectionPlate_Thick/2.0),
                      Point3D(pt) + (T.GetBasisVectorZ() * self.ErectionPlate_Thick/2.0) + (T.GetBasisVectorY() * -self.auto_ErectionPlate_Height())))
        pairs.append((Point3D(pt) + (T.GetBasisVectorZ() * -self.ErectionPlate_Thick/2.0),
                      Point3D(pt) + (T.GetBasisVectorZ() * -self.ErectionPlate_Thick/2.0) + (T.GetBasisVectorY() * -self.auto_ErectionPlate_Height())))

        return pairs

def addLayoutWeld(self, mtrl):
        mb, minus, stbk = getMin(self)
        s = Shape(mb.section_size)
        TransMat, RotMat = TransformBasedOnWebOrFlange(self)
        j = -1 if self.End in ['Left'] else 1
        ##TransMat[0] = TransMat[0] + (j*self.ErectionPlate_Thick/2.0)
        T = TransformT(self, TransMat = TransMat, RotMat = RotMat)
        for pair in LayoutPoints(self, T, mb, minus, stbk):
                layout = Layout3D.Layout3D()
                for pt in list(pair):
                        layout.add_node(pt, .5)
                layout.set_depth_vectors(depthvector(self,pair[0],pair[1]), True)
                w1 = Weld()
                w1.Length = self.ErectionPlate_Thick + 0.1
                w1.Material = [mtrl]
                w1.Type = self.ErectionPlate_WeldType
                w1.Size = self.ErectionPlate_WeldSize
                w1.layout = layout
                w1.FieldWeld = 'No'
                w1.create()

def TransformBasedOnMainMaterial(self, rp):
	print('TransformBasedOnMainMaterial')
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	j = -1 if self.End in ['Right'] else 1
	TransMat = [0.0,0.0,0.0]
	RotMat = [0.0,0.0,0.0]	
	return TransMat, RotMat

def TransformT(self, end = 'left', TransMat = [0.0,0.0,0.0], RotMat = [0.0,0.0,0.0]):
	j = -1 if self.End in ['Right'] else 1
	T = self.MemberMainMaterialXform()
	T = x3d.Transform3D(T.GetBasisVectorX(),T.GetBasisVectorY(),T.GetBasisVectorZ(),self.pt)
	T.Translate(Point3D(TransMat[0],TransMat[1],TransMat[2]))
	T.RotateX(RotMat[0])
	T.RotateY(RotMat[1])
	T.RotateZ(RotMat[2])
	return T

def depthvector(self,pt1,pt2):
	T = x3d.MemberTransform(pt1,pt2)
	return Point3D(pt2 + T.GetBasisVectorZ()*0.005)


def TransformBasedOnWebOrFlange(self):
        mb ,minus , stbk = getMin(self)
        s = Shape(mb.section_size)

        if self.End in ['Right']:
                j = -1
                y_rot = 180.0
        else:
                j = 1
                y_rot = 0.0

        TransMat = [0.0,0.0,0.0]
        RotMat = [0.0,0.0,0.0]
        if s.mtrl_type in ['Tube']:
                if mb.centered in ['No']:
                        if mb.SideToStick in ['Short']:
                                print("stick to short")
                                trans_x = self.SuppMem_Thickness
                                trans_y = s.SL_depth/2.0 - s.thick
                                trans_z = s.LL_depth/2.0
                                
                                TransMat = [
					j*(trans_x),
                                        -trans_y,
                                        trans_z,
                                ]
                                RotMat = [math.radians(180.0),math.radians(y_rot),math.radians(0.0)]
                        else:
                                trans_x = self.SuppMem_Thickness
                                trans_y = s.LL_depth/2.0 - s.thick
                                trans_z = s.SL_depth/2.0
                                TransMat = [
					j*(trans_x),
                                        -trans_y,
					trans_z
				]
                                RotMat = [math.radians(0.0),math.radians(y_rot),math.radians(0.0)]
                else:
                        print("centered yes connect to flange")
                        trans_x = 0.0
                        trans_y = 0.0
                        trans_z = 0.0
                        TransMat = [
				j*(trans_x),
				trans_y,
				trans_z,
			]
                        RotMat = [math.radians(0.0),math.radians(y_rot),math.radians(0.0)]
        return TransMat, RotMat
