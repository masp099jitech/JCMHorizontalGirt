from Component import GetLiveComponentsOnMember
import sds2.obj as obj
from Designable.Proxies import MtrlCut
from Designable.Proxies import Weld
from Designable.Proxies import RectPlate
import model
from shape import Shape
from Point3D import Point3D
from Transform3D import Transform3D
import Transform3D as x3d
from JiTechAPI.Lists import customcolors
import JiTechAPI.BasisTesting as BT
import Designable.Existing as DE
from member import Member
import Layout3D 

import math

end_str = {0:'left',
           1:'right'
           }

end_str_up = {0:'Left',
              1:'Right'
              }
              
def AddCapPlate(self):
	if self.ClosurePlateType not in ['None']:
		self.pt = Point3D(model.member(self.member_number).ends[self.Endid].location)
		self.T = Transform3D(BT.Mem_X(self,self.member_number) ,BT.Mem_Y(self,self.member_number),BT.Mem_Z(self,self.member_number),self.pt)

		rp = RectPlate()
		rp.Member = self.member_number
		rp.Point1 = self.pt 
		rp.Point2 = self.pt + (self.T.GetBasisVectorX() * (self.auto_ClosurePlLength()))
		rp.MaterialGrade =  self.ClosurePlGrade
		rp.Width =  self.auto_ClosurePlHeight()
		rp.Thickness =  self.auto_ClosurePlThickness()
		rp.MaterialOriginPoint =  "Center"
		rp.MaterialType =  "Plate"
		rp.WorkpointSlopeDistance = rp.Point1.Distance(rp.Point2)
		#rp.BottomOperationTypeRightEnd = 'Clip'
		#rp.BottomClipRight = self.BotRightclipWidth
		#rp.BottomLengthRight = self.BotRightclipLenght
		rp.MaterialColor3d = customcolors['component']
		TransMat, RotMat = TransformBasedOnMainMaterial(self, rp)
		T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
		rp.SetTransform(T)
		rp.Add()
		if self.ClosurePlAddWeld:
			addLayoutWeld(self,rp,DE.NextMainMaterialOfMember(self.member_number),T)

def TransformBasedOnMainMaterial(self, rp):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	j = -1 if self.End in ['Right'] else 1
	TransMat = [0.0,0.0,0.0]
	RotMat = [0.0,0.0,0.0]
	clip = self.auto_ClosurePlClip()
	if s.mtrl_type in ['Angle']:#NOT DONE
		centered_shift = (s.SL_depth/2.0) if mb.centered in ['Yes'] else 0.0
		if self.ToeIO():
			rp.BottomOperationTypeLeftEnd = 'Clip'
			rp.BottomClipLeft = clip
			rp.BottomLengthLeft = clip
			if self.ClosurePlateType in ['Capped']:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) - (self.auto_ClosurePlThickness()/2.0)),
				-self.auto_ClosurePlHeight()+centered_shift,
				0.0
				]
				RotMat = [math.radians(180.0),math.radians(-90.0),math.radians(0.0)]
			else:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) + (self.auto_ClosurePlThickness()/2.0) + self.ClosurePlXOffset),
				-(self.auto_ClosurePlHeight()+self.Thickness())+centered_shift,
				-self.Thickness()
				]
				RotMat = [math.radians(180.0),math.radians(-90.0),math.radians(0.0)]
		else:
			rp.TopOperationTypeLeftEnd = 'Clip'
			rp.TopClipLeft = clip
			rp.TopLengthLeft = clip
			if self.ClosurePlateType in ['Capped']:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) - (self.auto_ClosurePlThickness()/2.0)),
				centered_shift,
				0.0,
				]
				RotMat = [math.radians(0.0),math.radians(-90.0),math.radians(0.0)]
			else:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) + (self.auto_ClosurePlThickness()/2.0) + self.ClosurePlXOffset),
				-self.Thickness()+centered_shift,
				self.Thickness()
				]
				RotMat = [math.radians(0.0),math.radians(-90.0),math.radians(0.0)]
	elif s.mtrl_type in ['Channel','Cold Formed Channel']:#NOT DONE
		centered_shift = (s.depth/2.0) if mb.centered in ['Yes'] else 0.0
		if self.ToeIO():
			rp.BottomOperationTypeLeftEnd = 'Clip'
			rp.BottomClipLeft = clip
			rp.BottomLengthLeft = clip
			if self.ClosurePlateType in ['Capped']:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) - (self.auto_ClosurePlThickness()/2.0)),
				-self.auto_ClosurePlHeight()+centered_shift,
				0.0
				]
				RotMat = [math.radians(180.0),math.radians(-90.0),math.radians(0.0)]
			else:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) + (self.auto_ClosurePlThickness()/2.0) + self.ClosurePlXOffset),
				-(self.auto_ClosurePlHeight()+self.Thickness())+centered_shift,
				-self.Thickness()
				]
				RotMat = [math.radians(180.0),math.radians(-90.0),math.radians(0.0)]
		else:
			rp.TopOperationTypeLeftEnd = 'Clip'
			rp.TopClipLeft = clip
			rp.TopLengthLeft = clip
			if self.ClosurePlateType in ['Capped']:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) - (self.auto_ClosurePlThickness()/2.0)),
				centered_shift,
				0.0,
				]
				RotMat = [math.radians(0.0),math.radians(-90.0),math.radians(0.0)]
			else:
				TransMat = [
				j*(mb.auto_material_setback(end_str_up[self.Endid]) + (self.auto_ClosurePlThickness()/2.0) + self.ClosurePlXOffset),
				-self.Thickness()+centered_shift,
				self.Thickness()
				]
				RotMat = [math.radians(0.0),math.radians(-90.0),math.radians(0.0)]
	elif s.mtrl_type in ['Tube']:
		centered_shift_y = (self.auto_ClosurePlHeight()/2.0) if mb.centered in ['Yes'] else ((self.auto_ClosurePlHeight()-s.bf)/2.0)
		centered_shift_z = (self.auto_ClosurePlLength()/2.0) if mb.centered in ['Yes'] else (self.auto_ClosurePlLength()/2.0)
		rp.TopOperationTypeLeftEnd = 'Clip'
		rp.TopClipLeft = clip
		rp.TopLengthLeft = clip
		rp.TopOperationTypeRightEnd = 'Clip'
		rp.TopClipRight = clip
		rp.TopLengthRight = clip
		rp.BottomOperationTypeLeftEnd = 'Clip'
		rp.BottomClipLeft = clip
		rp.BottomLengthLeft = clip
		rp.BottomOperationTypeRightEnd = 'Clip'
		rp.BottomClipRight = clip
		rp.BottomLengthRight = clip
		TransMat = [
		j*(mb.auto_material_setback(end_str_up[self.Endid]) - (self.auto_ClosurePlThickness()/2.0)),
		centered_shift_y,
		centered_shift_z
		]
		RotMat = [math.radians(0.0),math.radians(90.0),math.radians(0.0)]
		
	return TransMat, RotMat

def TransformT(self, end = 'left', TransMat = [0.0,0.0,0.0], RotMat = [0.0,0.0,0.0]):
	j = -1 if self.End in ['Right'] else 1
	T = self.MemberMainMaterialXform()
	#T = Transform3D(BT.Mem_X(self,self.member_number),BT.Mem_Y(self,self.member_number),BT.Mem_Z(self,self.member_number),self.pt)
	T.Translate(Point3D(TransMat[0],TransMat[1],TransMat[2]))
	T.RotateX(RotMat[0])
	T.RotateY(RotMat[1])
	T.RotateZ(RotMat[2])
	#T.RotateYPost(90.0)#<-------------------------------HERE TESTER HERE
	return T

def LayoutPoints(self, T):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	clip = self.auto_ClosurePlClip()
	length = s.depth
	height = s.bf
	pairs = []
	j = -1 if self.End in ['Right'] else 1
	if s.mtrl_type in ['Tube']:
		pt = Point3D(T.t) + T.GetBasisVectorZ() * (j* (self.auto_ClosurePlThickness()/2.0))
		pt = pt + (T.GetBasisVectorX() * ((self.auto_ClosurePlLength()-length)/2.0)) - (T.GetBasisVectorY() * ((self.auto_ClosurePlHeight()-height)/2.0))

		pairs = [
		(Point3D(pt) +(T.GetBasisVectorZ()*0.005) + (T.GetBasisVectorX() * clip),Point3D(pt) + (T.GetBasisVectorX() * (clip+(length-clip*2.0)))),
		(Point3D(pt) +(T.GetBasisVectorZ()*0.005) + (T.GetBasisVectorX() * length) - (T.GetBasisVectorY() * clip),Point3D(pt) + (T.GetBasisVectorX() * length) - T.GetBasisVectorY() * (clip+(height-clip*2.0))),
		(Point3D(pt) +(T.GetBasisVectorZ()*0.005) - (T.GetBasisVectorY() * clip),Point3D(pt) - (T.GetBasisVectorY() * (clip+(height-clip*2.0)))),
		(Point3D(pt) +(T.GetBasisVectorZ()*0.005) - (T.GetBasisVectorY() * height) + (T.GetBasisVectorX() * clip),Point3D(pt) - (T.GetBasisVectorY() * height) + T.GetBasisVectorX() * (clip+(length-clip*2.0)))
		#(Point3D(pt),Point3D(pt) + T.GetBasisVectorY() *10.0),
		#(Point3D(T.t),Point3D(T.t) + T.GetBasisVectorZ() *10.0)
		]
	return pairs

def addLayoutWeld(self, mtrl, aux_mtrl,T):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	for pair in LayoutPoints(self, T):#((pt2,pt3))
		layout = Layout3D.Layout3D()
		for pt in list(pair):
			layout.add_node(pt,.5)
		layout.set_depth_vectors(depthvector(self,pair[0],pair[1]), True)
		#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pair[0]),T.GetBasisVectorZ(), 5.0, 0.5, pt2 = Point3D(pair[1]),color = (255,0,0) ).Add()
		wl = Weld()
		wl.Length = self.auto_ClosurePlThickness() + 0.1
		wl.WeldTo = [mtrl]
		wl.Material = [aux_mtrl]
		wl.Size = self.ClosurePlWeldSize
		wl.Type = 'Square groove' if s.mtrl_type in ['Tube'] else 'Fillet'#self.ClosurePlWeldType 
		wl.layout = layout
		wl.create()

def depthvector(self,pt1,pt2):
	T = x3d.MemberTransform(pt1,pt2)
	return Point3D(pt2 + T.GetBasisVectorZ()*0.005)


def weld_Add(self,mtrl,aux_mtrl):
	wl = Weld()
	wl.Length = self.auto_ClosurePlThickness() + 0.1
	wl.WeldTo = [mtrl]
	wl.Material = [aux_mtrl]
	wl.Size = self.ClosurePlWeldSize
	wl.Type = self.ClosurePlWeldType
	#wl.LeftSetback = getattr(self,prefix+"_LeftSetback")
	#wl.RightSetback = getattr(self,prefix+"_RightSetback")
	#wl.FieldWeld = getattr(self,prefix+"_FieldWeld")
	#wl.GrooveAngle = getattr(self,prefix+"_GrooveAngle")
	#if "Yes" in getattr(self,prefix+"_FilletBackUpWeld") and getattr(self,prefix+"_WeldType") in ['Square groove']:
	#    wl.arrow_fillet_back = "Yes" 
	wl.create()
