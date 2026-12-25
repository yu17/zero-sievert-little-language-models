# Side sleepers. The lower hand and folded legs stay planted. The coat
# expands first, then the cheek sinks back into the cuff on the exhale.
module SleepPose
  HEADS = {
    'deepseek'=>%w[
      ....B...WwWw
      .....BWwWHHBw
      ....WBHHBBBBBw
      ...BBBBBBHHBBb
      .BBbBBHPBBPPBb
      bHHbbBPPBPPPPb
      .bBbbBKKPPKKPb
      ..bbBbpPPPPpPb
      ...nbbbPPPPpp
    ],
    'gpt'=>%w[
      ..B.......B
      ..Db......Db
      ...HbHHHHHHHb
      ...BBHHHHHBBHb
      ..BHHHHBBHHHBB
      .BHHHBPBBHPPPB
      .BbBHHPPBPPPPb
      .bbBbBKKPPKKPb
      .bBBbbpPPPPpPb
      ...bbnbPPPPpp
    ],
    'claude'=>%w[
      .....BBBBBB
      ...YBHHHHHBB
      ..YAYBBBBHHBB
      .n.YBBBBBBHHBb
      nnbBBBPBnBPPBb
      .bbBHBPBPPPPPb
      .bBbbBKKPPKKPb
      .nbBbbpPPPPpPb
      ...bbnbPPPPpp
    ],
    'gemini'=>%w[
      ...B.......B
      ...Bt.....tB
      ...BttBBBBttB
      ..bBBBBHHHHBBb
      .TBBHHHBBBBHHB
      TRTBBBPPBHPPPB
      .TDBBBPPBPPPPb
      ..bDbBKKPPKKPb
      ..bDbbpPPPPpPb
      ...uDnbPPPPpp
    ]
  }.freeze
  SMALL_HEADS = {
    'deepseek'=>%w[...B..WwWw ....WwBHHBw ..BBBHBBBBb bHBbBBPBPPB .bHbBPPPPPBb ..bbBKKPPKKb. ...nbpPPPPpb],
    'gpt'=>%w[..B.....B ..DbHHHHDb ..BHHHHHHHb .BHBBHHBHHB .BHHBPBHPPB .BbBBPPPPPBb ..bBbKKPPKKb. ...nbpPPPPpb],
    'claude'=>%w[....BBBBB ..YBHHHHBb .YAYBBBBHHB .nYBBBPBPPB .bbBBPPPPPBb ..bBbKKPPKKb. ...nbpPPPPpb],
    'gemini'=>%w[..B.....B ..BtBBBttB ..BHBBBBHHB .TBBHHHBBHB TRTDBBPBPPB .TbDBPPPPPBb ..bDbKKPPKKb. ...uDpPPPPpb]
  }.freeze
  COATS = {
    'deepseek'=>%w[...BBWWnn ..nBWWWwn .nWwWbBWwn bBWwWWWWwb nbnwwwWwnn],
    'gpt'=>%w[...HHBHB ..HHBHHnb .BBHbWbnnB bHHBBHWHBb bbbnnbbbnn],
    'claude'=>%w[...nWWnn ..nnYJWWn .nnnJnnnYb nYYnnnJnnn nnwnwWwwbb],
    'gemini'=>%w[...nbWWn ..nbBnTnb .nBBnTTTnb bBHbbnTnnb nnbbWnwWwn]
  }.freeze
  SMALL_COATS = {
    'deepseek'=>%w[..BBWWn .nBWWww bWwWbWWb nnwwWwnn],
    'gpt'=>%w[..HHBBb .BHHnWW bBHbHHBb bbnnbbnn],
    'claude'=>%w[..nWWn .nYnWWb nnnnJnnn nnwWWwnn],
    'gemini'=>%w[..nBWWn .nBnTnb bBbnTTnb nbbWnwwn]
  }.freeze

  def sleeping(t,bed)
    breath=[0,1,1,1,0,0].fetch(t)
    settle=[0,0,1,1,0,0].fetch(t)
    flick=[0,0,0,1,1,0].fetch(t)
    dx=(@name=='deepseek' && !bed) ? -3 : 0
    x=14+dx
    # Swept hair and a loose curl under the ear, behind the bent knees.
    layer([x-3,9+@a,%w[....BHHB ..BBBHBB .bBHBBbb bBBBbbnn bbbnnbnn]])
    case @name
    when 'deepseek'
      tail=@small ? %w[b...B bBbBb .bDb ..DBbb ...nnb] : %w[b....bB bBb.bBb .bBDBb ...Db ...DBbb ....nDHbb .....nnbb]
      layer([x-9+2*@a,7+2*@a,tail],0,-flick)
    when 'gpt'
      wing=@small ? %w[....B ...BDb .bBDbn DBbnnn] : %w[......B ....BBb ...BHBbD .bBDBDnK DBbDnnbK n..nnnnn]
      layer([x-7+@a,6+2*@a,wing],0,-breath)
      layer([x-9+@a,11,%w[.bB Bb. Bbb..bn .bBHBBBb ..nbbbnn]])
    when 'gemini'
      layer([x-9+@a,7+@a,%w[.ttD u.DDB ...BB ...bHB ....bbBb .....nnb]],0,-flick)
    end
    # Socks, turned-out toes, and a curved shoulder. Extend the top of
    # the coat one row during the inhale without moving the hem.
    layer([x-7+@a,10+@a,%w[.KK Knwn .bWWn .nbbn ..Knn]])
    layer([x-5+@a,12,%w[.bbn Kwnnb KWWbw .Knnn]])
    rows=(@small ? SMALL_COATS : COATS).fetch(@name)
    rows=rows.first(2)+rows.drop(1) if breath==1
    layer([x-5+@a,15-rows.length,rows])
    face=(@small ? SMALL_HEADS : HEADS).fetch(@name)
    layer([x,14-face.length-settle,face])
    layer([x-1,13,%w[.bbnbBbw bBBbnnbw nnnnbbww]])
    layer([x+5-@a,13,%w[bppppp .wWPPPp nbwwppp]])
    layer([x+5-@a,13,%w[bwwpPp]]) if settle==1
    if @name=='deepseek' && !bed
      layer([24,12,%w[..mMMMm. .qmMRRMm qmqmMRMm mMMmMRMM]])
    end
    finish
  end
end
