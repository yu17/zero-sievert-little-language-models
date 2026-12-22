# Poses are played in order except for rollover (see Roll and the preview).
module Motion
  def self.alert(name)
    # The bark state lasts about 0.75s. Frame 2 must also work on its own
    # because the engine holds that frame for a trick.
    guard = {
      'deepseek'=>{arm: :sweep,tail_up:3},
      'gpt'=>{flare:2,arm: :brace},
      'claude'=>{arm: :point,swing:-1},
      'gemini'=>{arm: :spring,tail_up:3,lift:1}
    }.fetch(name)
    push={item: :none,step:1,shift:2,voice:true}.merge(guard)
    prep={item: :none,step:4,shift:-1,crouch:1,swing:1}
    ease={item: :none,step:4,shift:1,crouch:1,tail_up:1,flare:1,arm: :front}
    [{},prep,push,push.merge(shift:1,swing:-1),ease,
     prep.merge(blink:true),push.merge(swing:-1),ease,{}]
  end

  def self.howl(name)
    # A musical response can also be part of the favorite-song dance.
    # Stagger turns of the tail, the wing and the free arm between beats.
    12.times.map do |i|
      next {} if i==0 || i==11
      next({crouch:1,step:4,blink:true,item: :none}) if i==1 || i==10
      beat=i-2
      sway=[-1,-1,0,1,1,1,0,-1][beat]
      call={shift:sway,step:4,blink:true,voice:true,sing:beat,item: :none}
      case name
      when 'deepseek'
        call.merge(arm: :sweep,lean:-1,tail_up:[1,2,3,2,1,0,1,2][beat],swing:-sway)
      when 'gpt'
        call.merge(arm: :brace,flare:[1,2,2,1,0,1,2,1][beat],lean:-1,tail_up:beat%2)
      when 'claude'
        call.merge(item: :ledger,phase:beat%4==0 ? 1 : 0,arm:beat%4<2 ? :point : :front,
                   swing:-sway,bow:beat%4==3 ? 1 : 0)
      when 'gemini'
        call.merge(arm:beat%4<2 ? :sweep : :spring,step:beat.even? ? 1 : 3,
                   lift:beat%4==1 ? 1 : 0,tail_up:beat%4,crouch:beat%4==3 ? 1 : 0)
      end
    end
  end

  def self.list(name)
    idle = [{}, {}, {swing:-1}, {swing:-1}, {bow:1}, {blink:true}, {}, {}]
    run = [1,3,2,0,1,3,2,0].each_with_index.map do |stride,i|
      {step:stride,sprint:true,swing:[0,-1,-1,0,0,-1,-1,0][i],
       bow:[0,1,1,0][i%4],lift:i%4==0 ? 1 : 0,tail_up:i%4,
       arm:i<4 ? :back : :running,item: :none}
    end
    special = case name
    when 'deepseek'
      [{}, {blink:true}, {bowl:1}, {bowl:2}, {bowl:3}, {item: :basin}, {item: :basin,phase:1},
       {item: :basin,phase:1,blink:true}, {item: :basin,phase:2}, {item: :basin}, {bowl:3}, {bowl:2}, {bowl:1}, {}]
    when 'gpt'
      [{}, {swing:-1}, {phase:1}, {phase:2}, {guard:1}, {guard:2}, {guard:2,blink:true},
       {guard:2}, {guard:1}, {phase:1}, {}]
    when 'claude'
      [{}, {bow:1}, {item: :ledger}, {item: :ledger,blink:true}, {item: :ledger,phase:1},
       {item: :ledger,phase:2}, {item: :ledger}, {item: :ledger,bow:1}, {phase:1}, {}, {blink:true}]
    when 'gemini'
      [0,1,2,2,3,1,2,2,3,0].each_with_index.map do |n,i|
        {item: :star_reach,phase:n,bow:i==3 || i==7 ? 1 : 0,step:[0,3,1,1,2][i%5],tail_up:n,
         swing:i.even? ? -1 : 0,lift:i==4 || i==8 ? 1 : 0,blink:i==9}
      end
    end
    sit={seated:true,item: :none}
    curled={rest:true,blink:true,item: :none}
    shake=[:right,:center,:left,:left,:left,:center,:right,:right].map.with_index do |side,i|
      {turn:side,blink:i==5}
    end
    {
      'idle'=>[5,idle],
      'run'=>[14,run],
      'idle2'=>[(special.size/1.5).ceil,special],
      'sleep'=>[3,[curled,curled,curled.merge(breath:true),curled.merge(breath:true),curled,curled]],
      'sniff'=>[6,[0,1,2,3,2,3,1,0].map{|i| {bow:i,lean:i/2,item: :none,blink:i==3}}],
      'howl'=>[10,howl(name)],
      'bark'=>[12,alert(name)],
      'sit'=>[7,[{}, {bow:1,item: :none}, sit, sit.merge(blink:true),sit]],
      'paw'=>[6,[nil,:front,:up,:front,:up,:front,nil].map{|a|sit.merge(arm:a)}],
      'rollover'=>[7,[sit]+(1..6).map{|i| {roll:i}}+[{}]],
      'playdead'=>[7,[{item: :none,voice:true},{bow:1,blink:true},sit.merge(blink:true),curled.merge(dead:true),curled.merge(dead:true),curled.merge(dead:true)]],
      'headshake'=>[5,shake],
      'headtilt'=>[6,[{}, {lean:1}, {lean:2}, {lean:2,blink:true}, {lean:2}, {lean:1}]]
    }
  end

  def self.bowl_study
    [{}, {blink:true,bow:1}, {bowl:1,blink:true}, {bowl:2,blink:true}, {bowl:3},
     {bowl:4}, {bowl:5,bow:1}, {bowl:6,bow:2}, {bowl:7,bow:2}, {bowl:5,bow:2}, {bowl:6,bow:1}]
  end
end
