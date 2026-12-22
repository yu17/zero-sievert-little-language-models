#!/usr/bin/env ruby
# Build the two ages, pack one mod, and make a self-contained review page.
require 'json'
require 'base64'
require 'tmpdir'
require_relative 'art/pose'
require_relative 'art/youth'
require_relative 'art/motion'
require_relative 'art/items'
Dir.chdir(__dir__)
update=ARGV.first=='--workshop-update' && ARGV.size==2 && !ARGV.last.start_with?('--')
playtest=ARGV==['--items']
abort 'Usage: ruby build.rb [--adults] [--observations] | --items | --workshop-update AUTHOR_MOD_FOLDER' unless update || playtest || (ARGV-%w[--adults --observations]).empty?
version=File.read('VERSION').strip
abort 'Invalid VERSION' unless /\Av\d+\.\d+\.\d+\z/.match?(version)
adults=ARGV.include?('--adults')
obs=ARGV.include?('--observations')
# All variants share the same folder, menu title and co-op ID.
identity=JSON.parse(File.read('content/identity.json'))
dir=identity.fetch('folder')
title=identity.fetch('name')
abort 'Expected the mod title as the archive folder' unless dir==title
abort 'Unexpected mod ID' unless identity.fetch('id')=='fishy.littlelanguagemodels'
abort 'Invalid title' unless /\A[A-Za-z0-9 ]+\z/.match?(title)
flavor=adults ? 'adults' : 'growth'
flavor+='-observations' if obs
flavor+='-items' if playtest
standard=flavor=='growth'
chars=JSON.parse(File.read('content/characters.json'))
voices=JSON.parse(File.read('content/voices.json'))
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

def breed_registration(key,data)
  <<~CS
    if ( PetBreedExists("#{key}") == false ) {
        if ( PetBreedAdd("#{key}", #{source(data)}) == false ) {
            ModLog("Could not register #{key}")
        }
    }
  CS
end

def species_registration(name,spec,groups,dest)
  # Resolve all names before registering their species. Keep the DLC fallback
  # available for this companion if any of its streams fail to load.
  key="bc_#{name}"
  loads=[]
  spec[:sounds]=groups.transform_values do |keys|
    keys.map do |clip|
      raise "Unexpected sound #{clip}" unless /\A[a-z_]+\z/.match?(clip)
      id="fishy_#{key}_#{clip}"
      file="#{name}-#{clip}.ogg"
      path=File.join('design','voices',file)
      raise "Not a Vorbis file: #{path}" unless File.binread(path,64).include?("\x01vorbis")
      FileUtils.cp(path,File.join(dest,'sounds',file))
      loads<<%Q{if ( SoundLoad("#{id}", "sounds/#{file}") == "" ) { _#{key}_loaded = false }}
      id
    end
  end
  raise "Repeated sound for #{key}" unless loads.uniq==loads
  <<~CS
    if ( PetSpeciesExists("#{key}") == false ) {
        let _#{key}_spec = #{source(spec)}
        let _#{key}_loaded = true
        #{loads.join("\n    ")}
        if ( _#{key}_loaded == false ) {
            StructRemove(_#{key}_spec, "sounds")
            ModLog("Voice load failed for #{key}. Using DLC audio.")
        }
        if ( PetSpeciesAdd("#{key}", _#{key}_spec) == false ) {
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
  FileUtils.mkdir_p(File.join(dest,'sounds'))
  chars.each do |name,c|
    kind="bc_#{name}"
    breed="#{kind}_01"
    lines=words.fetch(name)
    want=keys+(c['like']=='cat' ? %w[hiss purr] : [])
    raise "Check #{name} word keys" unless want.sort==lines.keys.sort
    raise "Missing growth placeholders" unless lines['young_days'].include?('[N]') && lines['young_grown'].include?('[NAME]')
    lines.values.flatten.each{|s| raise "Empty or long line #{s}" if s.empty? || s.length>42}
    spec={name:c['name'],title:"Adopt #{c['name']}",like:c['like'],words:lines,names_f:[c['name']],names_m:[c['name']]}
    scripts[0]<<species_registration(name,spec,voices.fetch(c['like']),dest)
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
    scripts[1]<<breed_registration(breed,params)
  end
  Raster.sheet('design/adults.png',[preview.first],9)
  Raster.sheet('design/comparison.png',preview,9)
  thumbnail(File.join(dest,'icon.png'),preview.first)
  FileUtils.cp('content/CREDITS.md',dest)
  script=scripts.flatten.join("\n")
  # The HUD experiment has its own enter_hub callback. Keep it separate.
  if standard || playtest
    item_script=File.read('content/items.script')
    Items.write(dest,item_script)
    script+="\n"+item_script
  end
  if obs
    FileUtils.mkdir_p(File.join(dest,'hud'))
    FileUtils.cp('design/bowl-adult.png',File.join(dest,'hud/bowl.png'))
    lookup=chars.keys.each_with_index.map{|key,i|["bc_#{key}",i]}.to_h
    script+="\nbc_index = #{source(lookup)}\nbc_names = #{source(chars.values.map{|c| c['name']})}\nbc_lines = #{source(context)}\n"
    script+=File.read('content/observations.script')
  end
  File.write(File.join(dest,'init.script'),<<~CS)
    -- #{title}. Generated from content/, art/ and design/voices/ by build.rb.
    if ( ModApiGetVersion() < 5 ) {
        ShowMessage("#{title} needs Mod API 5.")
    } else {
    #{script}
    }
  CS
  # Only the standard Growth build is advertised for co-op. The experimental
  # HUD is solo-only.
  details=adults ? 'Adult adoption.' : 'Raise four voiced pets from youth to adulthood.'
  mode=obs ? 'Experimental solo HUD.' : (standard ? 'Solo and co-op.' : 'Solo test.')
  mode='Food and fetch playtest.' if playtest
  details='Raise them, buy or craft six items and play fetch with a Return Key.' if standard
  description="Adopt DeepSeek, ChatGPT, Claude and Gemini from Nina. #{details} #{mode} Requires The Underdogs (and cats) DLC. Noncommercial fan art based on designs by ZipZipPipe and 上善无形."
  File.write(File.join(dest,'meta.ini'),<<~META)
    [mod]
    name=#{title}
    id=#{identity.fetch('id')}
    description=#{description}
    version=#{version}
    author=fishy
    tags=#{standard ? 'pets,coop,Misc' : 'pets'}
    coop=required
  META
  # Keep the original v0.4.1 download intact. New packages are versioned.
  archive="#{title.tr(' ','-')}-#{flavor}-#{version}.zip"
  raise 'zip failed' unless system('zip','-q','-r',archive,dir,chdir:tmp)
  FileUtils.mv(File.join(tmp,archive),File.join('dist',archive),force:true)
  File.write('Preview.html',File.read('tools/preview.html').sub('/* DATA */'){JSON.generate(data).gsub('</','<\\/')})
end
puts "#{flavor}: #{chars.size} species, #{count} frames, #{words.values.flat_map(&:values).flatten.size} built-in lines."
if update
  abort 'Update verification failed' unless system('python3','tools/verify.py','--growth-only')
  abort 'No Workshop update staged' unless system('python3','tools/workshop.py','--stage',ARGV.last)
else
  puts 'Manual build only. Use --workshop-update with the original author folder before publishing.'
end
