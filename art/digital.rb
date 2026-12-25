# Digital Poop. Original six-frame glitch and particle grids.
require_relative 'raster'

module Digital
  FPS = 3
  FRAMES = 6
  SIZES = { 'small'=>[11,15], 'large'=>[13,18] }.freeze
  P = {
   'K'=>'0c101c', 'D'=>'1c2145', 'n'=>'243d72', 'm'=>'17628c',
   'b'=>'148fa5', 'a'=>'29c5bc', 't'=>'62e9cf', 'T'=>'a2fbe8',
   'W'=>'e2fff7', 's'=>'5364ae', 'p'=>'9754ac', 'P'=>'e567ae',
   'C'=>'55efff', 'c'=>'2daadc','g'=>'4d8786','u'=>'42606a'
  }
  SMALL=%w[
   .....KK....
   ...KKtK....
   ...KTabK...
   ...KnnK....
   ..KTaabmK..
   .KtabmnnDK.
   ..KDnbbmK..
   .KTtaabbmK.
   KtabmmnnnDK
   .KmmnnnnDK.
   ..KKKKKKK..
  ]
  BIG=%w[
   .......KK....
   ......KtK....
   ....KKTaK....
   ...KTtabmK...
   ...KmmnnDK...
   ..KtaabbbmK..
   .KWTtabmnnDK.
   .KmmnnnDDDK..
   ..KDnnbbbmK..
   .KTtaaaabmmK.
   KtabbmmnnnnDK
   .KmmnnnnnnDK.
   ..KKKKKKKKK..
  ]
  # Two streams of cool pixels rise off the silhouette.
  BITS=[
   [[1,5,'b'],[2,4,'u'],[8,2,'g']],
   [[2,4,'a'],[2,3,'g'],[8,1,'u'],[9,5,'b']],
   [[1,3,'u'],[2,2,'c'],[9,4,'t']],
   [[2,1,'g'],[8,3,'P'],[9,3,'p'],[9,2,'u']],
   [[1,5,'u'],[8,2,'a'],[7,2,'g'],[9,1,'g']],
   [[1,6,'g'],[8,1,'g'],[8,0,'u']]
  ]
  def self.sprite(j,t)
   w,h = j==0 ? [11,15] : [13,18]
   body=(j==0 ? SMALL : BIG).map(&:dup)
   rows=Array.new(h-body.size){'.'*w}+body
   BITS[t].each do |x,y,k|
     x+= x<5 ? 0 : 2*j
     rows[y][x]=k if rows[y][x]=='.'
   end
   if j==1
    [[[11,5,'g']],[[10,4,'a']],[[10,3,'u'],[4,2,'p']],[[9,2,'c']],[[2,6,'b'],[9,1,'g']],[[2,5,'u']]][t].each{|x,y,k|rows[y][x]=k if rows[y][x]=='.'}
   end
   # A moving highlight, a displaced band and its split-color afterimage.
   tear=lambda do |y,d,c|
     row=rows[y]
     indices=row.size.times.select{|x|row[x]!='.'}
     out='.'*w
     indices.each do |x|
      to=x+d
      out[to]=row[x] if to.between?(0,w-1)
     end
     indices.each{|x|out[x]=c if out[x]=='.'}
     edge=d>0 ? indices.last+d : indices.first+d
     out[edge.clamp(0,w-1)] = c=='p' || c=='P' ? 'C' : 'P'
     rows[y]=out
   end
   case t
   when 1
    rows[-5].tr!('Tab','Wta')
    rows[-3].tr!('nam','mtn')
   when 2
    tear.call(-7,1,'p')
    rows[-6].tr!('nD','sn')
    rows[-7][4,2]='tC'
    rows[-3].tr!('am','tb')
   when 3
    tear.call(-8,-2,'C')
    tear.call(-7,-2,'C')
    tear.call(-5,1,'P')
    if j==1
     tear.call(-10,1,'p')
     rows[-5][7,3]='CCW'
    else
     rows[-5][6,2]='CC'
    end
   when 4
    tear.call(-8,1,'p')
    rows[-4][2,3]='cCt'
    rows[-4][-3,2]='ps'
   when 5
    rows[-7].tr!('ab','ta')
    rows[-2][6]='s'
   end
   rows
  end


  def self.write(dest)
    SIZES.each_with_index do |(key,(w,h)),j|
      frames=FRAMES.times.map{|t|sprite(j,t)}
      raise "Invalid digital strip: #{key}" unless frames.uniq.size==FRAMES &&
        frames.all?{|rows|rows.length==h && rows.all?{|r|r.length==w}}
      Raster.png(File.join(dest,"digital-#{key}.png"),w*FRAMES,h) do |x,y|
        pixel=frames[x/w][y][x%w]
        P.fetch(pixel) unless pixel=='.'
      end
    end
  end
end
