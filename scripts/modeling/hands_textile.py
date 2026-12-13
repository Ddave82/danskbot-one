"""User-requested textile hand study. Separate geometry, preserved body masters."""
import bpy
import math
from mathutils import Vector

def material(name,color,roughness=.5,metal=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Roughness'].default_value=roughness
 p.inputs['Metallic'].default_value=metal
 return m

def build():
 cloth=material('Textile study | woven graphite',(.075,.085,.087),.66)
 p=cloth.node_tree.nodes.get('Principled BSDF');p.inputs['Sheen Weight'].default_value=.32
 tree=cloth.node_tree
 tex=tree.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=2600;tex.inputs['Detail'].default_value=2
 coord=tree.nodes.new('ShaderNodeTexCoord');tree.links.new(coord.outputs['Object'],tex.inputs['Vector'])
 wave=tree.nodes.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='DIAGONAL';wave.inputs['Scale'].default_value=650
 tree.links.new(coord.outputs['Object'],wave.inputs['Vector'])
 mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.64
 tree.links.new(tex.outputs['Fac'],mix.inputs[1]);tree.links.new(wave.outputs['Color'],mix.inputs[2])
 bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.00019
 tree.links.new(mix.outputs[0],bump.inputs['Height']);tree.links.new(bump.outputs[0],p.inputs['Normal'])
 pad=material('Textile study | grip silicone',(.027,.033,.036),.42)
 trim=material('Textile study | dorsal alloy',(.24,.27,.28),.3,.72)
 thread=material('Textile study | stitching',(.18,.20,.20),.76)
 col=bpy.data.collections.new('Textile hand study');bpy.context.scene.collection.children.link(col)
 def loft(name,rows,mat,parent,n=40):
  vs=[]
  for z,x,y,w,d in rows:
   for i in range(n):
    t=i*math.tau/n
    a,b=math.cos(t),math.sin(t)
    vs.append((x+w*math.copysign(abs(a)**.72,a),y+d*math.copysign(abs(b)**.72,b),z))
  faces=[tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))]
  faces +=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],faces);mesh.materials.append(mat)
  ob=bpy.data.objects.new(name,mesh);col.objects.link(ob);ob.parent=parent
  for poly in mesh.polygons:poly.use_smooth=True
  sub=ob.modifiers.new('Tailored curvature','SUBSURF');sub.levels=sub.render_levels=2
  return ob
 def seam(name,points,parent):
  data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=.00032;data.bevel_resolution=2
  s=data.splines.new('POLY');s.points.add(len(points)-1)
  for point,co in zip(s.points,points):point.co=(*co,1)
  ob=bpy.data.objects.new(name,data);col.objects.link(ob);ob.parent=parent;data.materials.append(thread)
 for side in ('R','L'):
  wrist=bpy.data.objects['V6_Wrist_Pivot_'+side]
  for ob in list(bpy.data.collections['Hands'].objects):
   if ob.name=='Palm_'+side or ob.name.startswith((side+'_Finger',side+'_Thumb')):bpy.data.objects.remove(ob,do_unlink=True)
  sign=1 if side=='R' else -1
  loft('Textile palm '+side,[(-.007,0,0,.020,.014),(-.012,0,0,.022,.015),(-.030,0,0,.029,.017),(-.057,0,-.001,.031,.015),(-.070,0,-.002,.027,.013)],cloth,wrist)
  loft('Palm pad '+side,[(-.021,0,-.014,.013,.002),(-.027,0,-.016,.020,.0025),(-.053,0,-.016,.023,.0025),(-.060,0,-.014,.017,.002)],pad,wrist)
  for f,(x,length) in enumerate(zip([-.024,-.008,.008,.024],[.072,.081,.075,.058])):
   x*=sign
   rows=[]
   for t,width in [(0,1),(.06,1),(.28,.97),(.34,.83),(.40,.93),(.62,.85),(.69,.72),(.75,.79),(.91,.67),(.98,.48),(1,.12)]:
    rows.append((-.064-t*length,x+sign*(f-1.5)*.0015*t,-.002-.014*t*t,.0061*width,.0068*width))
   loft(side+' textile finger '+str(f),rows,cloth,wrist)
   for k,t in enumerate([.17,.50,.84]):
    z=-.064-t*length;y=-.002-.014*t*t
    loft(side+' tendon bridge '+str(f)+' '+str(k),[(z+.007,x,y+.0062,.0038,.001),(z+.004,x,y+.0065,.0044,.0014),(z-.005,x,y+.006,.0037,.001),(z-.007,x,y+.0057,.002,.0005)],trim,wrist)
   seam(side+' finger seam '+str(f),[(x+.8*w,y,z) for z,x,y,w,d in rows[1:-1]],wrist)
  loft('Opposed thumb '+side,[(-.035,-sign*.023,0,.008,.008),(-.045,-sign*.032,-.005,.009,.009),(-.060,-sign*.042,-.010,.008,.008),(-.076,-sign*.044,-.016,.0075,.0078),(-.090,-sign*.042,-.021,.0062,.0065),(-.097,-sign*.040,-.024,.0025,.003)],cloth,wrist)
  for x in [-.019,.019]:seam(side+' dorsal stitch',[(z,x*(1+.1*math.sin(i*math.pi/12)),.016) for i,z in enumerate([-.015-i*.0038 for i in range(13)])],wrist)
 return cloth
