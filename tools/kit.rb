# Compile the two-language design sheet from the same pixel grids as the mod.
require 'tmpdir'
require 'base64'
require_relative '../art/pose'
require_relative '../art/items'
Dir.chdir(File.expand_path('..',__dir__))
sheet = File.read('tools/kit.html')
Dir.mktmpdir do |dir|
  sheet.gsub!(/@([a-z_]+)@/) do
    name=Regexp.last_match(1)
    path=File.join(dir,name+'.png')
    if ADULT.key?(name)
      pose=Pose.new(name,ADULT).render
      Raster.strip(path,[pose])
    else
      Items.draw(name,path)
    end
    "data:image/png;base64,"+Base64.strict_encode64(File.binread(path))
  end
end
File.write('design/kit.html',sheet)
