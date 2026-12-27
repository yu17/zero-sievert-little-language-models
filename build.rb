#!/usr/bin/env ruby
# Build the two ages, pack one mod, and make a self-contained review page.
require 'json'
require 'base64'
require 'tmpdir'
require_relative 'art/pose'
require_relative 'art/youth'
require_relative 'art/motion'
require_relative 'art/items'
require_relative 'art/digital'
require_relative 'art/bed_sleep'
Dir.chdir(__dir__)
abort 'Usage: ruby build.rb' unless ARGV.empty?
version=File.read('VERSION').strip
abort 'Invalid VERSION' unless /\Av\d+\.\d+\.\d+\z/.match?(version)
# Use the same payload for manual installs, local tests and Workshop updates.
identity=JSON.parse(File.read('content/identity.json'))
dir=identity.fetch('folder')
title=identity.fetch('name')
abort 'Expected the mod title as the archive folder' unless dir==title
abort 'Unexpected mod ID' unless identity.fetch('id')=='fishy.littlelanguagemodels'
abort 'Invalid title' unless /\A[A-Za-z0-9 ]+\z/.match?(title)
chars=JSON.parse(File.read('content/characters.json'))
voices=JSON.parse(File.read('content/voices.json'))
words=JSON.parse(File.read('content/words.json'))
context=JSON.parse(File.read('content/context.json'))
triggers=JSON.parse(File.read('content/triggers.json'))
checkin=JSON.parse(File.read('content/checkin.json')).keys.to_h{|key| [key,"llm.checkin.#{key}"]}
remarks=triggers.keys.to_h{|key| [key,chars.keys.map{|actor| "llm.#{actor}.#{key}.1"}]}
raise 'Missing caption labels' unless triggers.keys==context.keys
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

def breed_registration(name,key,data)
  <<~CS
    if ( PetBreedExists("#{key}") == false ) {
        if ( PetBreedAdd("#{key}", #{source(data)}) == false ) {
            ModLog(Translate("llm.#{name}.log.breed"))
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
        StructSet(_#{key}_spec, "title", Translate("llm.#{name}.adopt"))
        let _#{key}_loaded = true
        #{loads.join("\n    ")}
        if ( _#{key}_loaded == false ) {
            StructRemove(_#{key}_spec, "sounds")
            ModLog(Translate("llm.#{name}.log.voice"))
        }
        if ( PetSpeciesAdd("#{key}", _#{key}_spec) == false ) {
            ModLog(Translate("llm.#{name}.log.species"))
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
data={chars:chars, words:words, context:context, triggers:triggers, atlas:{}, digital:{}}
preview=[[],[]]
count=0
scripts=[[],[]]
FileUtils.mkdir_p(%w[dist design])
Dir.mktmpdir do |tmp|
  dest=File.join(tmp,dir)
  FileUtils.mkdir_p(File.join(dest,'sounds'))
  Digital.write(File.join(dest,'home'))
  gpu=BedSleep.gpu
  gpu_file=File.join(dest,'home/gpu.png')
  Raster.strip(gpu_file,gpu,BedSleep::WIDTH,BedSleep::HEIGHT)
  data[:gpu]={w:BedSleep::WIDTH,h:BedSleep::HEIGHT,origin:BedSleep::ORIGIN,
              frames:gpu.size,fps:BedSleep::FPS,src:Base64.strict_encode64(File.binread(gpu_file))}
  basins={basin:BedSleep::BASIN_ORIGIN,basin_left:BedSleep::BASIN_LEFT_ORIGIN}
  basins.each do |key,origin|
    frames=BedSleep.with_basin(gpu,left:key==:basin_left)
    path=File.join(dest,"home/gpu-#{key.to_s.tr('_','-')}.png")
    Raster.strip(path,frames,BedSleep::BASIN_WIDTH,BedSleep::BASIN_HEIGHT)
    data[key]={w:BedSleep::BASIN_WIDTH,h:BedSleep::BASIN_HEIGHT,origin:origin,
               frames:frames.size,src:Base64.strict_encode64(File.binread(path))}
  end
  chars.each do |name,c|
    kind="bc_#{name}"
    breed="#{kind}_01"
    lines=words.fetch(name)
    want=keys+(c['like']=='cat' ? %w[hiss purr] : [])
    raise "Check #{name} word keys" unless want.sort==lines.keys.sort
    raise "Missing growth placeholders" unless lines['young_days'].include?('[N]') && lines['young_grown'].include?('[NAME]')
    # Keep each variant as its own descriptor so the DLC still chooses the line.
    bank=lines.to_h do |action,value|
      ids=Array(value).each_index.map{|i| "llm.#{name}.#{action}.#{i+1}"}
      [action,value.is_a?(Array) ? ids : ids.first]
    end
    spec={name:c['name'],like:c['like'],words:bank,names_f:[c['name']],names_m:[c['name']]}
    scripts[0]<<species_registration(name,spec,voices.fetch(c['like']),dest)
    params={species:kind,name:c['name'],speed:c['speed'],voice:c['voice'],prey:c['prey'],shadow:'small'}
    atlas=data[:atlas][name]={}
    [ADULT,YOUTH].each_with_index do |art,age|
      stage=age==0 ? 'adult' : 'youth'
      atlas[stage]={}
      pose=Pose.new(name,art)
      strips={}
      actions=Motion.list(name)
      # The native breed table accepts only one sleep key. The second
      # strip is a local draw override on the same six-frame clock.
      fps,sleep_frames=actions.fetch('sleep')
      actions['bed_sleep']=[fps,sleep_frames.map{|f| f.merge(bed:true)}]
      actions['bowl']=[10,Motion.bowl_study] if name=='deepseek'
      actions.each do |action,(fps,sequence)|
        frames=sequence.map{|p| pose.render(**p)}
        preview[age]<<frames.first if action=='idle'
        raise "empty #{action}" if frames.any?(&:empty?)
        relative=action=='bed_sleep' ? "home/#{name}-#{stage}.png" : "sprites/#{name}/#{stage}/#{action}.png"
        study=action=='bowl'
        packed=!study
        full=if study
               "design/bowl-#{stage}.png"
             else
               File.join(packed ? dest : tmp,relative)
             end
        if action=='bed_sleep'
          frames=frames.map.with_index{|frame,t| BedSleep.hover(frame,t)}
          Raster.strip(full,frames,Raster::W,BedSleep::SLEEP_HEIGHT)
        else
          Raster.strip(full,frames)
        end
        count+=frames.size if packed
        atlas[stage][action]={frames:frames.length,fps:fps,src:Base64.strict_encode64(File.binread(full))}
        if action=='bed_sleep'
          atlas[stage][action].merge!(w:Raster::W,h:BedSleep::SLEEP_HEIGHT,origin:BedSleep::SLEEP_ORIGIN)
        end
        strips[action]={file:relative,frames:frames.size,fps:fps} if packed && action!='bed_sleep'
      end
      params[age==0 ? :sprites : :puppy_sprites]=strips unless strips.empty?
    end
    scripts[1]<<breed_registration(name,breed,params)
  end
  Raster.sheet('design/adults.png',[preview.first],9)
  Raster.sheet('design/comparison.png',preview,9)
  thumbnail(File.join(dest,'icon.png'),preview.first)
  FileUtils.cp('content/CREDITS.md',dest)
  abort 'Localization export failed' unless system('python3','-B','tools/localization.py',dest)
  script=%w[english chinese_simplified chinese_traditional].map do |lang|
    %Q{LanguageAddStrings("#{lang}", "lang/#{lang}.csv")}
  end.join("\n")+"\n"+scripts.flatten.join("\n")
  item_script=File.read('content/items.script')
  Items.write(dest,item_script)
  script+="\n"+item_script
  script+=%Q{\nSpriteLoad("fishy_bc_gpu", "home/gpu.png", #{gpu.size}, false, #{BedSleep::ORIGIN.join(', ')})\n}
  script+=%Q{SpriteSetSpeed("fishy_bc_gpu", #{BedSleep::FPS} / 60)\n}
  basins.each do |key,origin|
    script+=%Q{SpriteLoad("fishy_bc_gpu_#{key}", "home/gpu-#{key.to_s.tr('_','-')}.png", #{data[key][:frames]}, false, #{origin.join(', ')})\n}
  end
  # SpriteSetSpeed takes frames per simulation step (60 steps per second).
  Digital::SIZES.each do |size,(w,h)|
    key="fishy_bc_digital_#{size}"
    src=Base64.strict_encode64(File.binread(File.join(dest,"home/digital-#{size}.png")))
    data[:digital][size]={w:w,h:h,frames:Digital::FRAMES,fps:Digital::FPS,src:src}
    script+=%Q{\nSpriteLoad("#{key}", "home/digital-#{size}.png", #{Digital::FRAMES}, false, #{w/2}, #{h-1})\n}
    script+=%Q{SpriteSetSpeed("#{key}", #{Digital::FPS} / 60)\n}
  end
  # Reuse the first frame of each existing idle strip for the local HUD.
  treats={'deepseek'=>'bc_tuna_rice','gpt'=>'bc_reset_card','claude'=>'bc_book','gemini'=>'bc_tpu'}
  roster={}
  chars.each_with_index do |(key,c),i|
    icon="fishy_bc_face_#{key}"
    frames=data[:atlas][key]['adult']['idle'][:frames]
    script+=%Q{\nSpriteLoad("#{icon}", "sprites/#{key}/adult/idle.png", #{frames}, false, 17, 8)\n}
    roster["bc_#{key}"]={pos:i,breed:"bc_#{key}_01",name:c['name'],color:c['color'],icon:icon,treat:treats.fetch(key)}
    %w[adult youth].each do |age|
      sprite="fishy_bc_bed_#{key}_#{age}"
      bed=data[:atlas][key][age]['bed_sleep']
      script+=%Q{SpriteLoad("#{sprite}", "home/#{key}-#{age}.png", #{bed[:frames]}, false, #{bed[:origin].join(', ')})\n}
      script+=%Q{SpriteSetSpeed("#{sprite}", #{bed[:fps]} / 60)\n}
      roster["bc_#{key}"]["bed_#{age}"]=sprite
    end
  end
  script+="bc_roster = #{source(roster)}\nbc_lines = #{source(remarks)}\nbc_ui = #{source(checkin)}\n"
  script+=File.read('content/bunker.script')+"\n"
  script+=File.read('content/observations.script')
  File.write(File.join(dest,'init.script'),<<~CS)
    -- #{title}. Generated from content/, art/ and design/voices/ by build.rb.
    if ( ModApiGetVersion() < 5 ) {
        ShowMessage("#{title} needs Mod API 5.")
    } else {
    #{script}
    }
  CS
  description=identity.fetch("description")
  File.write(File.join(dest,'meta.ini'),<<~META)
    [mod]
    name=#{title}
    id=#{identity.fetch('id')}
    description=#{description}
    version=#{version}
    author=fishy
    tags=pets,coop,Misc
    coop=required
  META
  # Keep the original v0.4.1 download intact. New packages are versioned.
  archive="#{title.tr(' ','-')}-growth-#{version}.zip"
  raise 'zip failed' unless system('zip','-q','-r',archive,dir,chdir:tmp)
  FileUtils.mv(File.join(tmp,archive),File.join('dist',archive),force:true)
  File.write('Preview.html',File.read('tools/preview.html').sub('/* DATA */'){JSON.generate(data).gsub('</','<\\/')})
end
puts "Growth #{version}: #{chars.size} species, #{count} companion frames, #{Digital::FRAMES*Digital::SIZES.size} Digital Poop frames, #{words.values.flat_map(&:values).flatten.size} built-in lines."
abort 'Package verification failed' unless system('python3','tools/verify.py')
abort 'Text review export failed' unless system('python3','tools/dialogue_review.py')
require_relative 'tools/kit'
