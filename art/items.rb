require_relative 'pantry'
# Original 16px inventory icons and a smaller in-flight toy on centered canvases.
module Items
  PALETTE = {
    'K'=>'161520','W'=>'fff5d8','w'=>'ded8bf','s'=>'9998a0','n'=>'23303a','N'=>'345051',
    'm'=>'4c7260','p'=>'ef8863','r'=>'ab4841','Y'=>'ffcd50','A'=>'ffef96','o'=>'e37d37',
    'u'=>'9d3976','t'=>'fa84b7','T'=>'a1fff4','b'=>'504490','B'=>'787ee7',
    'j'=>'429d9c','S'=>'626577'
  }.freeze
  def self.draw(name,path)
    rows=Pantry::ART.fetch(name)
    size=rows.size
    raise "Invalid item grid: #{name}" unless rows.all?{|row| row.size==size}
    Raster.png(path,size,size) do |x,y|
      c=rows[y][x]
      PALETTE.fetch(c) unless c=='.'
    end
  end

  def self.write(dest,script)
    script.scan(%r{"items/([a-z_]+)\.png"}).flatten.uniq.each do |name|
      draw(name,File.join(dest,'items',name+'.png'))
    end
  end
end
