require_relative 'adult'
require_relative 'raster'

class Pose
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
      raise "out of frame #{@name} at #{x},#{y}" unless (1..32).include?(x) && (1..15).include?(y)
      [[1,0],[-1,0],[0,1],[0,-1]].each{|a,b| surface[[x+a,y+b]]=Raster::INK }
    end
    surface.merge(@ink)
  end

  def prop(item,n)
    case item
    when :rice
      layer([19,10+@a,%w[..WRR.. .WWWWw. KMRMMmK .qmMmK.]],n==2 ? 1 : 0, n==1 ? -1 : 0)
      layer([18,12+@a,%w[P......p]])
    when :battery
      layer([19,10+@a,%w[.A.. KYYK KqqK KYnK]],0,n>0 ? -1 : 0)
      layer([21,8+@a,%w[.Y. YAY .Y.]],2,-1) if n==2
      layer([18,12+@a,%w[P....P]])
    when :book
      layer([18,10+@a,%w[.WWWw KDDDK KDYDK KDbbK]])
      layer([17,12+@a,%w[P.....p]])
    when :ledger
      layer([17,10+@a,%w[.Ww.wW. KWWwWWK KDDBDDK .KKKKK.]],0,n==1 ? -1 : 0)
      layer([17,12+@a,%w[P.....p]])
      layer([19,9+@a,%w[.W WW]]) if n==2
    when :star
      dx,dy=[[0,0],[1,-2],[2,-3],[1,-1]][n]
      layer([22,9+@a,%w[..P .WP nb]],0,dy/2)
      layer([26,6+@a,%w[.T. TRT .t.]],dx,dy)
    end
  end

  # A separate steel bowl prop. Its path is authored at native resolution.
  def bowl_position(frame)
    case frame
    when 1 then [20,1+2*@a,%w[.mMMm mRRMm RMMmmq]]
    when 2 then [24,2+@a,%w[Mm. MRm MMm Mmq mq.]]
    when 3 then [25,6+@a,%w[RMMMm .mRMm ..mq.]]
    when 4 then [25,10,%w[MRMMmm .mRMm. ..mq..]]
    when 5 then [26,12,%w[.MRMMm. ..mMm.. ...q...]]
    when 6 then [26,13,%w[.mMMm mRRMm RMMmmq]]
    end
  end

  def face(dx,dy,blink,bare,tilt)
    x,y,original=@piece[:head]
    rows=original.dup
    if @piece[:bare] && bare
      top=@piece[:bare][2]
      rows[0,top.length]=top
    end
    rows.each_with_index do |r,i|
      shift=i<3 ? tilt : (i<6 ? tilt/2 : 0)
      # Keep the preceding row available to identify the lower iris pixel.
      row=r.chars.map.with_index do |c,k|
        next c unless c=='E' || c=='I'
        low=i>0 && rows[i-1][k]=='E'
        if blink
          low ? 'K' : 'P'
        elsif low && @name=='gemini'
          k<(@small ? 8 : 9) ? 'u' : 'l'
        elsif low
          'I'
        else
          'E'
        end
      end.join
      layer([x+dx+shift,y+dy+i,[row]])
    end
  end

  def floor_pose(dead,breath)
    # Repose the head and draw a curled body. A sleeping pet keeps its motifs.
    face(0,0,true,@name=='deepseek',0)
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
      layer([26,13,%w[.mMMm mRRMm RMMmmq]])
    end
  end

  def render(blink:false, item: :normal, step:0, swing:0, bow:0, phase:0, lift:0, bare:false,
             sprint:false, lean:0, arm:nil, seated:false, voice:false, sing:nil,
             guard:0, rest:false, breath:false, dead:false, tilt:0, roll:0, bowl:0)
    @ink.clear
    if rest
      floor_pose(dead,breath)
      return finish
    end
    if roll>0
      # Tuck the feet and tail during the somersault so the silhouette fits.
      face(0,0,true,false,0)
      layer([14,10+@a,%w[.bWWb. bnWWnb .bnnn. .K..K.]])
      rot={}
      @ink.each do |(x,y),p|
        u,v=x-17,y-8
        roll.times{u,v=-v,u}
        rot[[u,v]]=p
      end
      bottom=rot.keys.map(&:last).max
      rot.each{|(x,y),p| @ink[[17+x,15-bottom+y]]=p}
      return finish
    end
    item={'deepseek'=>:none,'gpt'=>:battery,'claude'=>:book,'gemini'=>:star}.fetch(@name) if item==:normal
    drop=seated ? 1 : 0
    layer(@piece[:tail],swing,@name=='gpt' ? 0 : swing.abs*-1)
    layer(@piece[:wing],0,swing)
    layer(@piece[:hair],swing,0)
    sock=@piece[:foot]
    feet=case step
         when 0 then "#{sock}K..#{sock}K"
         when 1 then "#{sock}K......#{sock}K"
         when 2 then "K#{sock}K."
         when 3 then "K...#{sock}K"
         end
    layer([step==1 ? 13 : 15,15-lift,[feet]]) unless seated
    layer(@piece[:coat],0,drop)
    layer([20,15,["#{sock}#{sock}K"]]) if seated
    if @name=='gemini' && item==:star
      layer([12,12+@a,%w[Pwb]])
    end
    dx=lean+(sprint ? 1 : 0)
    dy=bow+drop
    face(dx,dy,blink,item==:rice || bare || bowl>0,tilt)
    layer([20+dx,9+dy+2*@a,['r']]) if voice || sing
    layer([25,6+@a,%w[.YY .Y. YY.]],sing,-sing) if sing
    if guard>0
      layer([12,10,%w[...BHB ..BbDBH .BbDDnBn BbDDn..n Dn..n]],guard*2,0)
    end
    case arm
    when :front then layer([21,10+@a+drop,%w[..P bWP]])
    when :back then layer([12,11+@a,%w[.wb P..]])
    when :up then layer([22,7+@a+drop,%w[...P ..WP .wW bB]])
    end
    prop(item,phase)
    layer(bowl_position(bowl)) if bowl>0
    finish
  end
end
