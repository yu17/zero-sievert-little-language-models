# PNG output for the project's pixel notation. No sampling, stroke smoothing
# or imported game textures. A frame is a sparse map [x, y] => hex colour.
require 'zlib'
require 'fileutils'

module Raster
  W=34
  H=17
  INK='0b0b10'.freeze
  def self.chunk(kind, data)
    [data.bytesize].pack('N') + kind + data + [Zlib.crc32(kind + data)].pack('N')
  end
  def self.png(path, width, height)
    FileUtils.mkdir_p(File.dirname(path))
    palette=Hash.new { |h,c| h[c]=[c ? c+'ff' : '00000000'].pack('H*') }
    raw=String.new(encoding:Encoding::BINARY)
    height.times do |y|
      raw << 0
      width.times { |x| raw << palette[yield(x,y)] }
    end
    File.binwrite(path,"\x89PNG\r\n\x1a\n".b+chunk('IHDR',[width,height,8,6,0,0,0].pack('NNC5'))+
       chunk('IDAT',Zlib::Deflate.deflate(raw,9))+chunk('IEND',''))
  end

  def self.strip(path,frames,w=W,h=H)
    png(path,w*frames.size,h){ |x,y| frames[x/w][[x%w,y]] }
  end

  def self.sheet(path,grid,zoom=10)
    cw=W+2
    ch=H+3
    png(path,grid.map(&:size).max*cw*zoom,grid.size*ch*zoom) do |x,y|
      i,px=(x/zoom).divmod(cw)
      j,py=(y/zoom).divmod(ch)
      frame=grid[j][i]
      frame && frame[[px-1,py-2]] || ((i+j).even? ? '808473' : '777c6f')
    end
  end
end
