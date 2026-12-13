"""Hand-built dining nook for the DanskBot home campaign still, in metres."""
import bpy
import math
import random
from mathutils import Vector

def finish(name, rgb, rough=.48, metal=0, grain=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    def node(typ):
        return t.nodes.new('ShaderNode'+typ)
    link=t.links.new
    p=t.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if grain:
        coord=node('TexCoord')
        vec=node('VectorMath')
        vec.operation='MULTIPLY'
        vec.inputs[1].default_value=grain
        link(coord.outputs['Object'],vec.inputs[0])
        noise=node('TexNoise')
        noise.inputs['Scale'].default_value=2.7
        noise.inputs['Detail'].default_value=4.5
        noise.inputs['Distortion'].default_value=.22
        link(vec.outputs[0],noise.inputs[0])
        ramp=node('ValToRGB')
        for el,v in zip(ramp.color_ramp.elements,[.50,1.28]):
            el.color=tuple(x*v for x in rgb)+(1,)
        link(noise.outputs[0],ramp.inputs[0])
        link(ramp.outputs[0],p.inputs['Base Color'])
        bump=node('Bump')
        bump.inputs['Strength'].default_value=.24
        bump.inputs['Distance'].default_value=.0006
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],p.inputs['Normal'])
    return m

def mesh(name,verts,faces,material,smooth=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    me.materials.append(material)
    ob=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth=smooth
    return ob

def box(pos,size,mat,r=.002):
    verts=[(x*size[0]/2,y*size[1]/2,z*size[2]/2) for z in (-1,1)
           for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    ob=mesh(mat.name,verts,faces,mat,False)
    ob.location=pos
    if r:
        mod=ob.modifiers.new('Round','BEVEL')
        mod.width=r
        mod.segments=4
        ob.modifiers.new('Normals','WEIGHTED_NORMAL')
    return ob

def turn(pos,profile,mat,steps=96):
    vs=[(r*math.cos(i*math.tau/steps),r*math.sin(i*math.tau/steps),z)
        for r,z in profile for i in range(steps)]
    faces=[(j+i,j+(i+1)%steps,j+(i+1)%steps+steps,j+i+steps)
           for j in range(0,len(vs)-steps,steps) for i in range(steps)]
    ob=mesh(mat.name,vs,faces,mat)
    ob.location=pos
    return ob

def stems(pos,bark,leaf):
    rand=random.Random(7)
    for i in range(12):
        a=i*2.39
        d=Vector((math.cos(a),math.sin(a),0))
        v=Vector(pos)
        spread=rand.uniform(.06,.32)
        h=rand.uniform(.31,.59)
        def loc(t):
            return v+d*(spread*t**1.45)+Vector((0,0,t*h))
        curve=bpy.data.curves.new('Branch','CURVE')
        curve.dimensions='3D'
        curve.bevel_depth=.00125
        spline=curve.splines.new('POLY')
        spline.points.add(12)
        for j,p in enumerate(spline.points):
            p.co=(*loc(j/12),1)
            p.radius=1.2-.95*j/12
        curve.materials.append(bark)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new('Sprig',curve))
        for j in range(12):
            t=.23+j*.069
            p=loc(t)
            phase=a+j*2.27
            long=Vector((math.cos(phase),math.sin(phase),rand.uniform(-.45,1.1))).normalized()
            wide=Vector((-math.sin(phase),math.cos(phase),rand.uniform(-1,1))).normalized()
            verts=[]
            for k in range(9):
                f=k/8
                for l in (-1,0,1):
                    edge=l*math.sin(f*math.pi)**.72
                    verts.append(p+long*f*.067+wide*edge*.014+Vector((0,0,.012*f*(1-2*f)+.003*abs(edge))))
            mesh('Olive',verts,[(k,k+1,k+4,k+3) for k in range(24) if k%3!=2],leaf[j%3])

def build(s,light,point):
    obs=bpy.data.objects
    for ob in s.objects:
        if ob.type=='LIGHT' or ob.name=='V66_Cove':
            ob.hide_render=True
    stone=finish('Limestone',(.62,.54,.425),grain=(17,17,32))
    plaster=finish('Chalk',(.68,.62,.56),.88,grain=(6,6,7))
    oak=finish('Fumed oak',(.29,.145,.061),grain=(54,38,1.4))
    elm=finish('Elm',(.40,.23,.112),grain=(1.1,50,45))
    nickel=finish('Bronze',(.28,.164,.081),.3,.82)
    iron=finish('Charcoal',(.025,.022,.021),.36,.42)
    clay=finish('Oxide',(.26,.094,.048),.6,grain=(80,80,80))
    porcelain=finish('Celadon',(.64,.632,.51),.21)
    coffee=finish('Brew',(.036,.012,.004),.16)
    sage=[finish('Leaf',c) for c in [(.107,.143,.062),(.048,.067,.028),(.168,.188,.09)]]
    box((0,0,-.04),(10,10,.10),elm)
    box((0,1.78,1.62),(9,.12,3.3),plaster)
    box((2.1,0,1.62),(.1,7,3.3),plaster)
    box((0,0,3.1),(8,9,.1),plaster)
    box((0,1.46,.44),(6,.51,.88),iron)
    for i in range(10):
        x=-2.56+i*.51
        box((x,1.185,.477),(.507,.05,.79),oak)
        box((x,1.16,.812),(.23,.028,.009),nickel)
    box((0,1.44,.911),(6,.61,.062),stone,.004)
    box((0,1.69,1.03),(6,.05,.18),stone)
    box((-.18,1.609,2.035),(3.86,.22,.036),elm)
    for x,h in [(-1.6,.25),(-1.4,.155),(.52,.22),(.66,.27),(.8,.193)]:
        turn((x,1.59,2.055),[(0,0),(.05,0),(.066,h*.24),(.042,h*.85),(.041,h),(.038,h),(.036,h-.02)],porcelain)
    for i in range(6):
        turn((-.96,1.58,2.056+i*.023),[(.04,0),(.053,.002),(.09,.04),(.09,.044),(.086,.045),(.04,.01),(0,.01)],stone)
    for i in range(3):
        board=box((.32+i*.17,1.51-i*.065,1.13),(.23,.026,.376-i*.042),elm,.011)
        board.rotation_euler.x=-.19-i*.08
    turn((-1.95,1.32,.943),[(.044,0),(.06,.01),(.102,.12),(.096,.19),(.036,.224),(.03,.266),(.026,.266),(.026,.20)],clay)
    stems((-1.95,1.32,1.196),oak,sage)
    # Kitchen island and first place setting.
    box((-.91,-.9,.885),(1.39,.81,.068),stone,.009)
    box((-.91,-.9,.414),(1.34,.765,.83),oak)
    x,y,z=-.52,-.72,.92
    turn((x,y,z),[(0,0),(.078,0),(.121,.014),(.12,.018),(.097,.014),(0,.005)],porcelain)
    turn((x,y,z+.006),[(.001,0),(.028,0),(.042,.023),(.044,.075),(.043,.079),(.041,.079),(.04,.077),(.038,.024),(0,.01)],porcelain)
    turn((x,y,z+.072),[(.038,0),(0,0)],coffee)
    bpy.ops.mesh.primitive_torus_add(major_radius=.022,minor_radius=.0045,location=(x-.048,y,z+.052),rotation=(math.pi/2,0,0))
    bpy.context.object.data.materials.append(porcelain)
    turn((-.89,-.825,.92),[(0,0),(.06,0),(.09,.024),(.124,.118),(.123,.127),(.117,.128),(.111,.11),(.064,.036),(0,.02)],elm)
    # Floating pendant and muntins outside the window cast long shadows.
    turn((-.96,-.49,1.74),[(.01,.003),(.19,.003),(.226,0),(.226,.003),(.21,.009),(.145,.042),(.095,.098),(.051,.12),(.026,.122),(.026,.155),(.003,.155),(.003,1.4)],iron)
    turn((-.96,-.49,1.73),[(0,-.023),(.09,-.02),(.13,0),(.125,.01)],porcelain)
    box((-2.54,1.565,1.49),(.18,.37,3),plaster)
    for y in [-2.4,-1.45,-.5,.45,1.4]:
        box((-2.54,y,1.44),(.13,.072,3),plaster)
    for z in [1.32,2.52]:
        box((-2.54,-.48,z),(.12,3.80,.056),plaster)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.19
    light('Day',(-2.66,-.24,1.75),(0,.05,1.38),196,3.1,2.5,(1,.959,.892))
    light('Fill',(.58,-2.36,2.2),(0,0,1.27),32,1.35,1.85,(.86,.94,1))
    light('Pendant',(-.96,-.49,1.70),(-.96,-.49,.9),3,.25,.25,(1,.68,.39))
    sun=bpy.data.lights.new('Sunlight','SUN')
    sun.energy=4.0
    sun.angle=.046
    sun.color=(1,.795,.563)
    ob=obs.new('Sunlight',sun)
    s.collection.objects.link(ob)
    ob.location=(-3,-2.65,2.31)
    point(ob,(0,0,1.22))
    c=s.camera
    c.location=(1.025,-3,1.48)
    point(c,(-.52,0,1.324))
    c.data.lens=49
    c.data.dof.use_dof=True
    c.data.dof.focus_distance=(c.location-Vector((0,-.08,1.57))).length
    c.data.dof.aperture_fstop=2.0
    c.data.dof.aperture_blades=9
    obs['V6_4_Head_Yaw_Anchor'].rotation_euler.z-=math.radians(14)
    s.view_settings.exposure=-.08
    s.cycles.sample_clamp_indirect=4
    s.cycles.diffuse_bounces=4

