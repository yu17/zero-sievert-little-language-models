# The atlas maps the animation names exposed by PetBreedAdd to authored poses.
# An unregistered flinch study lets us assess the bowl without inventing an event.
module Motion
  def self.list(name)
    idle = [{}, {}, {swing: -1}, {swing: -1, bow: 1}, {bow: 1}, {blink: true}, {}, {}]
    run = [1,3,2,0,1,3,2,0].each_with_index.map do |stride,i|
      {step: stride, sprint: true, swing: [0,-1,-1,0,0,-1,-1,0][i],
       bow: [0,1,1,0][i%4], lift: i%4==0 ? 1 : 0,
       arm: i<4 ? :back : :front, item: :none}
    end
    special = case name
    when 'deepseek'
      [{}, {blink:true}, {bowl:1}, {bowl:2}, {bowl:3}, {item: :rice}, {item: :rice,phase:1},
       {item: :rice,phase:1,blink:true}, {item: :rice,phase:2,bow:1}, {item: :rice}, {bowl:3}, {bowl:2}, {bowl:1}, {}]
    when 'gpt'
      [{}, {swing:-1}, {phase:1}, {phase:2}, {guard:1}, {guard:2}, {guard:2,blink:true},
       {guard:2}, {guard:1}, {phase:1}, {}]
    when 'claude'
      [{}, {bow:1}, {item: :ledger}, {item: :ledger,blink:true}, {item: :ledger,phase:1},
       {item: :ledger,phase:2}, {item: :ledger}, {item: :ledger,bow:1}, {phase:1}, {}, {blink:true}]
    when 'gemini'
      [0,1,2,2,3,1,2,2,3,0].each_with_index.map do |n,i|
        {phase:n,bow:i==3 || i==7 ? 1 : 0,step: [0,3,1,1,2][i%5],
         swing: i.even? ? -1 : 0,lift: i==4 || i==8 ? 1 : 0,blink:i==9}
      end
    end
    sit={seated:true, item: :none}
    curled={rest:true,blink:true, item: :none}
    {
      'idle'=>[5,idle],
      'run'=>[14,run],
      'idle2'=>[name=='gemini' ? 7 : 5,special],
      'sleep'=>[3,[curled,curled,curled.merge(breath:true),curled.merge(breath:true),curled,curled]],
      'sniff'=>[6,[0,1,2,3,2,3,1,0].map{|i| {bow:i,lean:i/2,item: :none,blink:i==3}}],
      'howl'=>[8,[{}, {item: :none,bow:1}]+8.times.map{|i| {item: :none,arm: :up,sing:i/2,lean:-1,blink:true,swing: -i%2}}+[{}]],
      'bark'=>[11,[0,1,2,1,0,1,2,1,0].map{|i| {item: :none,lean:i/2,arm: :front,voice:i>0,bow:i==0 ? 1 : 0}}],
      'sit'=>[7,[{}, {bow:1,item: :none}, sit, sit.merge(blink:true),sit]],
      'paw'=>[6,[nil,:front,:up,:front,:up,:front,nil].map{|a|sit.merge(arm:a)}],
      'rollover'=>[9,[{}, sit, {roll:1}, {roll:2}, {roll:3}, sit.merge(blink:true), {}]],
      'playdead'=>[7,[{item: :none,voice:true},{bow:1,blink:true},sit.merge(blink:true),curled.merge(dead:true),curled.merge(dead:true),curled.merge(dead:true)]],
      'headshake'=>[9,[0,-1,-2,0,2,1,0].map{|i| {lean:i,blink:i!=0,item: :none}}],
      'headtilt'=>[5,[{}, {tilt:1}, {tilt:2}, {tilt:2,blink:true}, {tilt:2}]]
    }
  end

  def self.bowl_study
    [{}, {blink:true,bow:1}, {bowl:1,blink:true}, {bowl:2,blink:true}, {bowl:3},
     {bowl:4}, {bowl:5,bow:1}, {bowl:6,bow:2}, {bowl:4,bow:2}, {bowl:6,bow:2}, {bowl:6,bow:1}]
  end
end
