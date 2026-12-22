# Body poses. Anchors describe the hip shift and the compression of the
# knees. Hands are drawn below the chin, including for the young rig.
module Gestures
  def prop(item,n,dx,dy)
    case item
    when :basin
      y=(n==1 && !@small ? 11 : 12)
      layer([16,y,Basin::HAND],n==2 ? 1 : 0)
      layer([15,13+@a,%w[PP...........PP]],n==2 ? 1 : 0)
    when :battery
      layer([19,11+@a,%w[.A.. KYYK KqqK KYnK]],dx,dy)
      layer([18,13+@a,%w[P....P]],dx,dy)
      layer([24,8+@a,%w[.Y. YAY .Y.]],dx,-n+1) if n>0
    when :book
      layer([18,11+@a,%w[.WWWw KDDDK KDYDK KDbbK]],dx,dy)
      layer([17,13+@a,%w[P.....p]],dx,dy)
    when :ledger
      layer([16,11+@a,%w[.MWw.wWM. KDWWwWWDK KDDDKDDDK .KKKKKKK.]],dx,dy)
      layer([16,13+@a,%w[P.......p]],dx,dy)
      layer([n==1 ? 20 : 19,10+@a,%w[.W WW]],dx,dy) if n>0
    when :star, :star_reach
      # Keep the spark on its own arc. Tuck the cuff in during the signature idle.
      sx,sy=[[0,0],[1,-2],[2,-3],[1,-1]][n]
      sleeve=item==:star_reach ? '.nbwP' : '.nbwWP'
      layer([21,11+@a,['.nb',sleeve]],dx,dy+(n==0 ? 1 : 0))
      layer([26,7+@a,%w[.T. TRT .t.]],sx,sy)
    end
  end

  def arms(style,dx,dy)
    y=11+@a
    case style
    when :running
      layer([21,y,%w[.nb. .wPP]],dx,dy)
    when :front
      layer([21,y,%w[.nb.. .nbwPP]],dx,dy)
    when :back
      layer([11,y,%w[...bb .wbb. PP...]],dx,dy)
    when :up
      layer([21,y-1,%w[.....PP ....ww. .nbbb..]],dx,dy)
    when :sweep
      layer([10,y,%w[.PPwnn.....nnwPP ..bbbn.....nbb]],dx,dy)
    when :brace
      layer([13,y,%w[.nb.......nnb .nwwP.....nbwPP]],dx,dy)
    when :point
      layer([21,y,%w[.nnwwPPP .nbbb...]],dx,dy)
      layer([13,y,%w[WWWw KDDK KDYK]],dx,dy) if @name=='claude'
    when :spring
      layer([12,y,%w[.bb.......bbwwP PPw.......bwwP]],dx,dy)
    when :rest
      layer([13,y,%w[.nb......nn .bw......bw .P.......p]],dx,dy)
    end
  end

  # A wider stance and separate follow-through for the tail and wings.
  def body(dx,drop,step,lift,swing,flare,tail_up,seated)
    tail_dx=[swing+dx,-2].max
    layer(@piece[:tail],tail_dx,-tail_up)
    if flare>0 && @name=='gpt'
      fan=if @small
            [5,6,%w[...nn ....BDn ..BHDnnn .BHDnnDDn BHbnnBBnn Dn..nb..n]]
          else
            [2,2,%w[.....B ....BBn .BHBBHBBn ..BHbDbBBn ...BnDDbBBn ..BbDDbnDBBn .BbDnnbnDDnn .Dnn..bn..n n.....n]]
          end
      layer(fan,flare==1 ? 1 : 0,flare==1 ? 1 : 0)
    else
      layer(@piece[:wing],0,swing)
    end
    layer(@piece[:hair],swing+dx/2,drop)
    sock=@piece[:foot]
    feet=case step
         when 0 then "#{sock}K..#{sock}K"
         when 1 then "#{sock}K......#{sock}K"
         when 2 then "K#{sock}K."
         when 3 then "K...#{sock}K"
         when 4 then "#{sock}K....#{sock}K"
         end
    layer([step==1 ? 13 : (step==4 ? 14 : 15),15-lift,[feet]],dx/2) unless seated
    # Shorten the coat from its top when crouching. Keep boots visible.
    x,y,cloth=@piece[:coat]
    cloth=cloth.drop(drop) if drop>0 && !seated
    layer([x,y,cloth],dx,drop)
    layer([20,15,["#{sock}#{sock}K"]]) if seated
  end

  def song(beat)
    x=26+(beat%3)
    y=[7,5,3,1][beat%4]
    notes={'deepseek'=>%w[.HR R.H .HR], 'gpt'=>%w[.Y. YAY .Y.],
           'claude'=>%w[.YY .Y. YY.], 'gemini'=>%w[.T. TRT .t.]}
    layer([x,y,notes.fetch(@name)])
    layer([x+3,y+3,['W']]) if beat.odd?
  end
end
