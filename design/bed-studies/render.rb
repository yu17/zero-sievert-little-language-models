# Optional 3 fps design previews. Run with Ruby and ffmpeg. The workout
# poses are archived here only and are never loaded into a game build.
require_relative '../../art/youth'
require_relative '../../art/bed_sleep'
require_relative '../../art/motion'
require_relative '../../art/pose'
require 'tmpdir'
Dir.chdir(__dir__)
FONT = Hash[('A'..'Z').to_a.zip(%w[
 25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755
 57775 25552 65644 25573 65655 34216 72222 55557 55552 55775 55255 55222 71247
])].merge(Hash[('0'..'9').to_a.zip(%w[75557 26227 71247 71217 55711 74617 64757 71122 75757 75713])]).merge(
 ' '=>'00000','/'=>'11244','.'=>'00002','+'=>'02720','-'=>'00700','>'=>'42124','*'=>'05250')
W=232
FG='f3ebce'; PAPER='d0d4bb'; MUTED='98a594'; AMBER='ffb969'; AQUA='8cdeca'; BASE='171e20'
def fill(x,y,w,h,col)
 h.times{|j|w.times{|i|@sheet[y+j][x+i]=col}}
end
def label(x,y,s,col=FG,z=1,center=false)
 x-=(s.size*4-1)*z/2 if center
 s.chars.each_with_index do |c,i|
  FONT.fetch(c).chars.each_with_index do |r,j|
   3.times{|b|fill(x+(i*4+b)*z,y+j*z,z,z,col) if r.to_i[2-b]==1}
  end
 end
end
def paint(pic,x,y)
 pic.each{|(i,j),c|@sheet[y+j][x+i]=c}
end
COLORS=COMMON.merge('k'=>'10151c','d'=>'25303b','g'=>'46555d','a'=>'748080','y'=>'d79b5c','l'=>'446575',
 'c'=>'5ab6c5','t'=>'adfff3','v'=>'753743','e'=>'eb483b','o'=>'ff8c64','z'=>'235059','h'=>'b6b899')
def art(rows)
 {}.tap do |pic|
  rows.each_with_index{|s,y|s.chars.each_with_index{|c,x|pic[[x,y]]=COLORS.fetch(c) unless c=='.'}}
 end
end
def shadow(x,y,w)
 fill(x-w/2-1,y,w+2,1,'252c2c')
 fill(x-w/2+2,y+1,w-4,1,'2b3230')
end
def board(y,accent)
 fill(8,y,W-16,42,'38413f')
 fill(8,y,216,2,'2c3634')
 fill(8,y+41,216,1,'525b53')
 4.times do |i|
  bx=8+i*54
  fill(bx,y+2,54,39,'3c4541') if i.odd?
  fill(bx,y+2,54,1,'59625a')
  fill(bx+2,y+4,1,1,'778074')
  fill(bx+51,y+4,1,1,'778074')
  fill(bx,y+30,54,1,'2e3835')
  fill(bx,y+31,54,1,'47524b')
  3.times{|j|fill(bx+43+j*3,y+38,2,1,j==0 ? accent : '57665a')}
  fill(bx,y+2,1,39,'303834') unless i==0
 end
end
def mat(x,y)
 shadow(x,y+3,26)
 fill(x-13,y-6,26,10,'18181f')
 fill(x-12,y-5,24,8,'6d3638')
 fill(x-12,y-5,24,1,'d65b43')
 fill(x-11,y-4,22,6,'453537')
 [x-10,x+9].each{|a|fill(a,y-4,1,6,'c3694c')}
end
def band(x,y,t)
 rows=[%w[.vvee. ..veeeo vvvveo eeevv.],
       %w[eeo... .veeeeo ...veo. .veev..],
       %w[...... eeeeee vvvveo. eeovv.]]
 paint(art(rows[t%3]),x-6,y-1)
 paint(art(%w[veeeeeeeeeo vvvvveeeeee]),x,y)
end
class Athlete < Pose
 def face(dx,dy,blink,bare,turn=:right)
  super(dx,dy,blink,true,turn)
 end
end
def training(id,i,x,y,t)
 up=[0,1,2,2,1,0][t]
 down=[1,1,0,0,0,1][t]
 pose=Athlete.new(id,ADULT)
 mat(x,y)
 dx=x-17
 dy=y-16
 case i
 when 0
  # Ragged two-beat squat with a metal bowl.
  pic=pose.render(item: :none,step:4,crouch:down,tail_up:up,blink:t==0,arm: :front)
  paint(pic,dx,dy)
  band(dx+13,dy+4+down,t)
  bx=dx+17;by=dy+11+down-up/2
  paint(art(%w[kkkkkkkkkkkkkkk k.............k .k...........k. ..k.........k.. ...k.......k... ....kkkkkkk....]),bx-1,by-1)
  paint(art(Basin::HAND),bx,by)
  fill(bx-1,by,2,1,'ffd9ac');fill(bx+12,by,2,1,'ffd9ac')
 when 1
  pic=pose.render(item: :none,flare:up,tail_up:up,crouch:down,step:4,arm:[:rest,:sweep,:up][up],blink:t==0)
  paint(pic,dx,dy)
  band(dx+13,dy+4+down,t)
  if up==2
   paint(art(%w[.A. AYA .A.]),dx-1,dy+2)
   paint(art(%w[.A. AYA .A.]),dx+28,dy+6)
  end
 when 2
  # A stack of books for a two-handed lift.
  pic=pose.render(item: :none,step:4,crouch:down,arm: :front,blink:t==3)
  paint(pic,dx,dy)
  band(dx+13,dy+4+down,t)
  bx=dx+25;by=dy+9+down-2*up
  paint(art(%w[..kkkkkkkkk. ..kYYYYYYyk. ..kvWWWWWwk. kkkkkkkkkkkk keeeeeeeeek. kvWWWWWWWwk. kkkkkkkkkkkk .kccccccccck]),bx-1,by-2)
  paint(art(%w[.kwwwwwwwwk .kkkkkkkkkk]),bx-1,by+6)
  paint(art(%w[.kPPk kwwPk kkkk.]),bx-3,by+4)
  paint(art(%w[kwwk kwkk]),bx-4,by+6) if up==2
 when 3
  jump=[0,0,3,6,2,0][t]
  dy-=jump
  pic=pose.render(item: :none,step:jump>1 ? 1 : 0,crouch:down,arm:[:rest,:sweep,:spring][up],tail_up:up,blink:t==1)
  paint(pic,dx,dy)
  band(dx+13,dy+4+down,t)
  if jump>0
   [dx+6,dx+28].each{|a|paint(art(%w[.t. tWt .t.]),a,dy+5)}
  end
 end
end

def export(file,h,fps=3,seconds=2)
  Dir.mktmpdir do |temp|
    (fps*seconds).times do |t|
      @sheet=Array.new(h){Array.new(W,BASE)}
      yield(t)
      Raster.png("#{temp}/frame#{t}.png",W,h){|x,y|@sheet[y][x]}
    end
    filter='scale=iw*5:ih*5:flags=neighbor,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none'
    abort 'GIF export failed' unless system('ffmpeg','-loglevel','error','-y','-framerate',fps.to_s,
      '-i',"#{temp}/frame%d.png",'-filter_complex',filter,'-loop','0',file)
  end
end

export('training.gif',71) do |t|
  label(8,5,'TRAINING',AMBER,2)
  label(165,8,'WARM UP / 3 FPS',MUTED)
  board(17,AMBER)
  ADULT.each_key.with_index do |id,i|
    x=35+i*54
    training(id,i,x,49,(t+i)%6)
    label(x,61,['BOWL SQUATS','WING STRETCH','BOOK LIFTS','STAR JUMPS'][i],PAPER,1,true)
  end
end

gpu=BedSleep.gpu
basin=BedSleep.with_basin(gpu)
basin_left=BedSleep.with_basin(gpu,left:true)
export('gpu-bed.gif',130,12,4) do |step|
  t=(step/4)%6
  label(8,5,'GPU BED',AQUA,2)
  label(161,8,'TWIN FAN / 3 FPS',MUTED)
  [ADULT,YOUTH].each_with_index do |parts,age|
    y=17+age*58
    board(y,AQUA)
    parts.each_key.with_index do |id,i|
      x=35+i*54
      left=id=='deepseek' && age==0
      x+=left ? 4 : -4 if id=='deepseek'
      shadow(x,y+39,26)
      if id=='deepseek'
        strip,origin=left ? [basin_left,BedSleep::BASIN_LEFT_ORIGIN] : [basin,BedSleep::BASIN_ORIGIN]
        paint(strip[[step,6].min*6+t],x-origin[0],y+25+BedSleep::ORIGIN[1]-origin[1])
      else
        paint(gpu[t],x-BedSleep::ORIGIN[0],y+25)
      end
      frame=(t+i)%6
      nap=Pose.new(id,parts).render(nap:frame,bed:true)
      sleeper=BedSleep.hover(nap,frame)
      sleeper=sleeper.transform_keys{|u,v| [Raster::W-1-u,v]} if left
      paint(sleeper,x-BedSleep::SLEEP_ORIGIN[0],y+25+BedSleep::ORIGIN[1]-BedSleep::SLEEP_ORIGIN[1])
      label(35+i*54,y+45,%w[DEEPSEEK CHATGPT CLAUDE GEMINI][i],PAPER,1,true) if age==0
    end
    label(10,y+4,age==0 ? 'ADULT' : 'YOUTH',AQUA)
  end
end
