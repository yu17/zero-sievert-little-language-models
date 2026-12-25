require_relative 'basin'
require_relative 'adult'
require_relative 'raster'

# A placed GPU uses the DLC bed's 26 x 15 footprint. The sleeper is drawn
# independently so we can keep the game's position, facing and nap clock.
module BedSleep
  WIDTH = 26
  HEIGHT = 15
  ORIGIN = [13,7].freeze
  SLEEP_HEIGHT = 29
  SLEEP_ORIGIN = [17,28].freeze
  LIFT = [0,1,2,2,1,0].freeze
  FPS = 3
  # Wide draw-only cells leave room beside the bed, with exactly the same
  # anchor on the fans. The last pose holds for the rest of the nap.
  BASIN_WIDTH = 41
  BASIN_HEIGHT = 34
  BASIN_ORIGIN = [13,26].freeze
  BASIN_LEFT_ORIGIN = [BASIN_WIDTH-BASIN_ORIGIN.first,BASIN_ORIGIN.last].freeze
  FALL = [
    [23,5,Basin::GROUND],
    [25,7,%w[.mMMm...... qmmRMMm.... mmqmMRMMm.. mMMm..mMMMm .......mMMm]],
    [28,10,%w[.Mm.... .MRM... mMRmm.. mqMRmm. .mqmMRm ..mmMMm ...mMMm .....Mm]],
    [28,19,%w[......mMMm. ....mMRMMm. ..mmqMRMmm. mMMmMMm..m. mM.........]],
    [28,29,Basin::GROUND],
    [28,26,%w[..mMMmm.... .mqMRRMMm.. .mMMMRMMmmm mMmmMMMMRMM ..qq.......]],
    [28,29,Basin::GROUND]
  ].freeze

  PALETTE = {
    'k'=>'10151c','d'=>'25303b','g'=>'46555d','a'=>'748080','y'=>'d79b5c',
    'l'=>'446575','c'=>'5ab6c5','t'=>'adfff3','h'=>'b6b899'
  }.freeze
  CASE = %w[
    ..kkkkkkkkkkkkkkkkkkkkkk..
    .kahaaaaggggggggaaaaaaahk.
    kagaaddddddggddddddddaagak
    kgdddddddddkggkdddddddddgk
    kgdddddddddkggkdddddddddgk
    kadddddddddkaakdddddddddak
    kgdddddddddkggkdddddddddgk
    kgdddddddddkggkdddddddddgk
    kgdddddddddkggkdddddddddgk
    kagddddddddggggdddddddggak
    kgggaaaaaaggggggaaaaaagggk
    kdkgggggggkcccckgggggggkdk
    kggdkdkdkdkddddkdkdkdkdggk
    .kkyyyyyyyyyyyyyyykkyyykk.
    ..kkkkkkkkkkkkkkkkkkkkkk..
  ].freeze
  RIM = %w[...gggg... .gckkkkcg. akkkkkkkka lkkkggkkkl gkkgaagkkg lkkkggkkkl .gckkkkcg. ...gggg...].freeze
  BLADES = [
    %w[.aggd. gkdlkg dlaglk klagld gkldkg .dgga.],
    %w[.adgd. gklklg ldagdk kdgadl glklkg .dgda.],
    %w[.akgd. lkldkg gdagll llgadg gkdlkl .dgka.]
  ].freeze

  def self.paint(pic, rows, x, y)
    rows.each_with_index do |row,j|
      row.each_char.with_index do |key,i|
        pic[[x+i,y+j]]=PALETTE.fetch(key) unless key=='.'
      end
    end
  end

  def self.gpu
    raise 'Check GPU dimensions' unless CASE.size==HEIGHT && CASE.all?{|row| row.size==WIDTH}
    LIFT.each_index.map do |t|
      pic={}
      paint(pic,CASE,0,0)
      [2,14].each do |x|
        paint(pic,RIM,x,2)
        paint(pic,BLADES[t%3],x+2,3)
        paint(pic,%w[tl cc],x+4,5)
      end
      pic[[11+[0,1,2,3,2,1][t],11]]=PALETTE['t']
      pic
    end
  end

  # Mirror the falling bowl and shadow around the bed anchor. The GPU
  # keeps its original orientation and fan phase in either direction.
  def self.with_basin(fans, left:false)
    ox,oy=left ? BASIN_LEFT_ORIGIN : BASIN_ORIGIN
    FALL.flat_map do |x,y,rows|
      bowl={}
      (28..38).each{|u| bowl[[u,33]]='202629'}
      ink={}
      rows.each_with_index do |row,j|
        row.each_char.with_index do |key,i|
          next if key=='.'
          ink[[x+i,y+j]]=COMMON.fetch(key)
          [[1,0],[-1,0],[0,1],[0,-1]].each{|a,b| bowl[[x+i+a,y+j+b]]=Raster::INK}
        end
      end
      bowl.merge!(ink)
      bowl=bowl.transform_keys{|u,v| [BASIN_WIDTH-1-u,v]} if left
      raise 'Basin clipped' unless bowl.keys.all?{|u,v| u.between?(0,BASIN_WIDTH-1) && v.between?(0,BASIN_HEIGHT-1)}
      fans.map do |fan|
        pic=fan.transform_keys{|u,v| [u+ox-ORIGIN.first,v+oy-ORIGIN.last]}
        pic.merge!(bowl)
      end
    end
  end

  # The extra transparent rows below the pet move only its drawing origin.
  # The gap above the fans is narrowest at the bottom of the two-pixel bob.
  def self.hover(curled, t)
    lift=LIFT.fetch(t)
    pic=curled.transform_keys{|x,y| [x,y+2-lift]}
    [-1,1].each do |side|
      phase=(t+(side==1 ? 3 : 0))%6
      x=SLEEP_ORIGIN.first+side*(13+phase/3)
      2.times{|i| pic[[x,19-phase+i]] ||= phase<3 ? '89f0de' : '519192'}
      pic[[SLEEP_ORIGIN.first+side*10,17+phase%3]] ||= '599896'
    end
    pic
  end
end
