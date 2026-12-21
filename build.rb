#!/usr/bin/env ruby
# Build the two ages, pack one mod, and make a self-contained review page.
require 'json'
require 'base64'
require 'tmpdir'
require_relative 'art/pose'
require_relative 'art/youth'
require_relative 'art/motion'
Dir.chdir(__dir__)
abort 'Usage: ruby build.rb [--adults] [--observations]' unless (ARGV-%w[--adults --observations]).empty?
adults=ARGV.include?('--adults')
obs=ARGV.include?('--observations')
dir='Bunker Companions'
flavor=adults ? 'adults' : 'growth'
flavor+='-observations' if obs
chars=JSON.parse(File.read('content/characters.json'))
words=JSON.parse(File.read('content/words.json'))
context=JSON.parse(File.read('content/context.json'))
keys=%w[woof woof_big yip growl attack yelp howl whine huff dig crunch bleh dizzy hunt hunt_got hunt_miss heavy praise young_days young_grown young_home]
raise 'Roster mismatch' unless chars.keys==ADULT.keys && chars.keys==YOUTH.keys && chars.keys==words.keys
raise 'Context rows do not match roster' unless context.values.all?{|v| v.size==chars.size && v.none?(&:empty?)}
def source(v)
  case v
  when Hash
    '{ '+v.map{|k,t| "#{k}: #{source(t)}"}.join(",\n        ")+' }'
  when Array
    '['+v.map{|t| source(t)}.join(', ')+']'
  else
    JSON.generate(v)
  end
end

def registration(kind,key,data)
  <<~CS
    if ( #{kind}Exists("#{key}") == false ) {
        if ( #{kind}Add("#{key}", #{source(data)}) == false ) {
            ModLog("Could not register #{key}")
        }
    }
  CS
end

def thumbnail(path,frame)
  # New icon in the same pixel notation, drawn from the four idle poses.
  Raster.png(path,256,256) do |x,y|
    i=(x/128)+2*(y/128)
    px=(x%128)/4+1
    py=(y%128)/4-7
    frame[i][[px,py]] || %w[647663 4e575b 4e575b 647663][i]
  end
end
data={chars:chars, words:words, context:context, atlas:{}}
preview=[[],[]]
count=0
scripts=[[],[]]
FileUtils.mkdir_p(%w[dist design])
Dir.mktmpdir do |tmp|
  dest=File.join(tmp,dir)
  chars.each do |name,c|
    kind="bc_#{name}"
    breed="#{kind}_01"
    lines=words.fetch(name)
    want=keys+(c['like']=='cat' ? %w[hiss purr] : [])
    raise "Check #{name} word keys" unless want.sort==lines.keys.sort
    raise "Missing growth placeholders" unless lines['young_days'].include?('[N]') && lines['young_grown'].include?('[NAME]')
    lines.values.flatten.each{|s| raise "Empty or long line #{s}" if s.empty? || s.length>42}
    spec={name:c['name'],title:"Adopt #{c['name']}",like:c['like'],words:lines,names_f:[c['name']],names_m:[c['name']]}
    scripts[0]<<registration('PetSpecies',kind,spec)
    params={species:kind,name:c['name'],speed:c['speed'],voice:c['voice'],prey:c['prey'],shadow:'small'}
    atlas=data[:atlas][name]={}
    [ADULT,YOUTH].each_with_index do |art,age|
      stage=age==0 ? 'adult' : 'youth'
      atlas[stage]={}
      pose=Pose.new(name,art)
      strips={}
      actions=Motion.list(name)
      actions['bowl']=[10,Motion.bowl_study] if name=='deepseek'
      actions.each do |action,(fps,sequence)|
        frames=sequence.map{|p| pose.render(**p)}
        preview[age]<<frames.first if action=='idle'
        raise "empty #{action}" if frames.any?(&:empty?)
        relative="sprites/#{name}/#{stage}/#{action}.png"
        study=action=='bowl'
        packed=(!adults || age==0) && !study
        full=if study
               "design/bowl-#{stage}.png"
             else
               File.join(packed ? dest : tmp,relative)
             end
        Raster.strip(full,frames)
        count+=frames.size if packed
        atlas[stage][action]={frames:frames.length,fps:fps,src:Base64.strict_encode64(File.binread(full))}
        strips[action]={file:relative,frames:frames.size,fps:fps} if packed
      end
      params[age==0 ? :sprites : :puppy_sprites]=strips unless strips.empty?
    end
    scripts[1]<<registration('PetBreed',breed,params)
  end
  Raster.sheet('design/adults.png',[preview.first],9)
  Raster.sheet('design/comparison.png',preview,9)
  thumbnail(File.join(dest,'icon.png'),preview.first)
  FileUtils.cp('content/CREDITS.md',dest)
  script=scripts.flatten.join("\n")
  if obs
    FileUtils.mkdir_p(File.join(dest,'hud'))
    FileUtils.cp('design/bowl-adult.png',File.join(dest,'hud/bowl.png'))
    lookup=chars.keys.each_with_index.map{|key,i|["bc_#{key}",i]}.to_h
    script+="\nbc_index = #{source(lookup)}\nbc_names = #{source(chars.values.map{|c| c['name']})}\nbc_lines = #{source(context)}\n"
    script+=File.read('content/observations.script')
  end
  File.write(File.join(dest,'init.script'),<<~CS)
    -- Bunker Companions. Generated from content/ and art/ by build.rb.
    if ( ModApiGetVersion() < 5 ) {
        ShowMessage("Bunker Companions needs Mod API 5.")
    } else {
    #{script}
    }
  CS
  File.write(File.join(dest,'meta.ini'),<<~META)
    [mod]
    name=Bunker Companions
    id=fishy.bunkercompanions
    description=Four companion species for the Underdogs DLC. #{adults ? 'Adult adoption.' : 'Young and adult stages.'}#{obs ? ' Experimental solo HUD.' : ''} Designs by ZipZipPipe and 上善无形. Noncommercial fan project.
    version=v0.3.0
    author=fishy
    tags=pets
  META
  # Update only our own named build outputs. Never touch an installation.
  archive="Bunker-Companions-#{flavor}.zip"
  raise 'zip failed' unless system('zip','-q','-r',archive,dir,chdir:tmp)
  FileUtils.mv(File.join(tmp,archive),File.join('dist',archive),force:true)
  File.write('Preview.html',File.read('tools/preview.html').sub('/* DATA */'){JSON.generate(data).gsub('</','<\\/')})
end
puts "#{flavor}: #{chars.size} species, #{count} frames, #{words.values.flat_map(&:values).flatten.size} built-in lines."
