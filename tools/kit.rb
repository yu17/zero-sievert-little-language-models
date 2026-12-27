# Compile the item sheet from the same labels and pixel grids as the mod.
require 'tmpdir'
require 'base64'
require 'cgi'
require 'csv'
require 'json'
require_relative '../art/pose'
require_relative '../art/items'
Dir.chdir(File.expand_path('..',__dir__))
sheet = File.read('tools/kit.html')
sheet.sub!('@version@',File.read('VERSION').strip)
english=CSV.read('content/lang/english.csv',headers:true).map{|row| row.fields}.to_h
chinese=%w[zh-Hans zh-Hant].map{|lang| JSON.parse(File.read("content/review-#{lang}.json")).fetch('items')}
sheet.gsub!(/@label:([a-z_]+)@/) do
  key=Regexp.last_match(1)
  en=CGI.escapeHTML(english.fetch("llm.item.#{key}.name"))
  hans,hant=chinese.map{|items| CGI.escapeHTML(items.fetch("bc_#{key}").fetch(0))}
  names=%Q{<span lang="zh-Hans">#{hans}</span>}
  names+=%Q{ · <span lang="zh-Hant">#{hant}</span>} unless hans==hant
  "<h3>#{en}</h3><p>#{names}</p>"
end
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
