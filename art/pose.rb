require_relative 'adult'
require_relative 'raster'

require_relative 'basin'
require_relative 'turn'
require_relative 'roll'
require_relative 'gestures'
require_relative 'sleep'

class Pose
  include Turn
  include Roll
  include Gestures
  include SleepPose
  def initialize(name, parts)
    @name=name
    @piece=parts.fetch(name)
    @pal=PALETTES.fetch(name)
    @small=parts != ADULT
    @a=@small ? 1 : 0
    @ink={}
  end

  def layer(chunk, dx=0, dy=0)
    return unless chunk
    ox,oy,rows=chunk
    rows.each_with_index do |line,j|
      line.chars.each_with_index do |c,i|
        next if c=='.'
        @ink[[ox+i+dx,oy+j+dy]]=@pal.fetch(c)
      end
    end
  end

  def finish
    surface={}
    @ink.each_key do |x,y|
      # Reserve one column of transparent padding outside the outline.
      raise "out of frame #{@name} at #{x},#{y}" unless (2..31).include?(x) && (1..15).include?(y)
      [[1,0],[-1,0],[0,1],[0,-1]].each{|a,b| surface[[x+a,y+b]]=Raster::INK }
    end
    surface.merge(@ink)
  end

  def floor_pose(dead,breath)
    # Repose the head and draw a curled body. A sleeping pet keeps its motifs.
    face(0,0,true,@name=='deepseek')
    head=@ink
    @ink={}
    layer(@piece[:tail],1,0)
    layer(@piece[:hair],2,1)
    layer(@piece[:wing],2,1)
    layer([11,12,%w[.bnWWww.. bBnWwWWWw nbwWWWwwb .nnnnnnbb]],0,0)
    layer([13,11,%w[.www. wWWw.]],0,breath ? -1 : 0)
    layer([9,12,%w[K..K KnnK]],0,0) if dead
    x0=head.keys.map(&:first).max
    y0=head.keys.map(&:last).min
    head.each{|(x,y),p| @ink[[17+y-y0,15-x0+x]]=p}
    if @name=='deepseek'
      # Set the basin beside her while she is lying down.
      @ink=@ink.transform_keys{|x,y| [x-2,y]}
      layer([21,12,Basin::GROUND])
    end
  end

  def render(blink:false, item: :normal, step:0, swing:0, bow:0, phase:0, lift:0,
             sprint:false, lean:0, arm:nil, seated:false, voice:false, sing:nil,
             guard:0, nap:nil, bed:false, rest:false, breath:false, dead:false, turn: :right, roll:0,
             bowl:0, shift:0, crouch:0, flare:0, tail_up:0)
    @ink={}
    return sleeping(nap,bed) unless nap.nil?
    if rest
      floor_pose(dead,breath)
      return finish
    end
    if roll>0
      tumble(roll)
      return finish
    end
    defaults={'deepseek'=>:none,'gpt'=>:battery,'claude'=>:book,'gemini'=>:star}
    item=defaults.fetch(@name) if item==:normal
    drop=seated ? 1 : crouch
    body(shift,drop,step,lift,swing,flare,tail_up,seated)
    dx=shift+lean+(sprint ? 1 : 0)
    dy=bow+drop
    face(dx,dy,blink,item==:basin || bowl>0,turn)
    layer([20+dx,9+dy+2*@a,['r']]) if voice
    song(sing) if sing
    if guard>0
      layer([12,10,%w[...BHB ..BbDBH .BbDDnBn BbDDn..n Dn..n]],guard*2)
    end
    # Tuck hands behind the coat before a deep bow brings the face down
    # to waist level. A youth has one less free row below the coat.
    arm=(bow>=2 ? :back : :rest) if arm.nil? && item==:none && !seated
    hand_y=[drop+bow,1-@a].min
    arms(arm,shift,hand_y)
    prop(item,phase,shift,hand_y)
    layer(Basin.flight(bowl,@small)) if bowl>0
    finish
  end
end
