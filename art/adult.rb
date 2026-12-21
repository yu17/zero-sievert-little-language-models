# Each letter is one opaque pixel. Origin is the top left of a 34 by 17 cell.
# Eyes E and I may blink. P is skin. K inks overlapping segments. Layers are
# deliberately independent for follow-through, held objects and crouching.
COMMON = {
  'K'=>'100f15','J'=>'302638','P'=>'ffd9ac','p'=>'d89171','E'=>'211830',
  'Y'=>'ffb73d','A'=>'fff2ae','W'=>'fff8eb','w'=>'c7bfca','s'=>'85849c',
  'q'=>'474f67','M'=>'b0bfcc','m'=>'667889','R'=>'f3faff','r'=>'d45a60'
}.freeze
PALETTES = {
  'deepseek'=>{'H'=>'81b3e4','B'=>'486fb2','b'=>'304d88','n'=>'192747','D'=>'334979','I'=>'15305a'},
  'gpt'=>{'H'=>'fffaf8','B'=>'e5dff1','b'=>'b5a8d5','n'=>'675d90','D'=>'9480b9','I'=>'412759'},
  'claude'=>{'H'=>'ffa351','B'=>'d66630','b'=>'9b3e23','n'=>'402329','D'=>'6f361e','I'=>'321b14'},
  'gemini'=>{'H'=>'95a4ff','B'=>'5967ca','b'=>'43449e','n'=>'242749','D'=>'9257cc','I'=>'46204e',
             't'=>'ff8ec4','T'=>'a1fff4','u'=>'ee65a0','l'=>'ffdc54'}
}.transform_values { |p| COMMON.merge(p) }.freeze

# x, y, rows. Top row of each head is y=1, foot soles y=15.
ADULT = {
  'deepseek'=>{
    tail:[3,6,%w[
      bb...bB
      bBb.bBb
      .bBDBb
      ...Db
      ...DBb
      ....DBbb
      ....nDBbbb
      .....nDHBbbb
      .......nnn
    ]],
    hair:[10,6,%w[....BBB ...BBbb ...Bbbn ..HBbbn ..Bbbb .BBbbn HBBbn bHb]],
    head:[11,1,%w[
      ......mmMMM
      .....mMRRMMM
      ....mMRRMmMMm
      ...mRRRMMMMMRm
      ....nbBBHHBBn
      .bBbbBHPBBPPb
      ..bHbbBPEPPEP
      ....nbBpEPPEP
      .....nbbPPpp
    ]],
    bare:[11,1,%w[
      .....Bb
      ......B.WwWw
      .....WwWHHBBw
      ....WBHHBBBBB
    ]],
    coat:[13,10,%w[
      ..nBBWWnn.
      .nDbnWWwn.
      .wnWwWWWw.
      bDWWWWWWwn
      nwwWWwWwwn
    ]],
    foot:'n', accent:'W'
  },
  'gpt'=>{
    tail:[3,11,%w[
      .bB.
      BD...b
      Bb..bBDb
      .BbBBHbBBbB
      ..DbDbBbbbn
    ]],
    wing:[3,4,%w[
      .....b.
      ....bBD
      ...bBnDDK
      ..bBbDDnK
      .bBnDDnnK
      .Dn..nDK.
      .........
    ]],
    hair:[9,5,%w[....HBb ...HHBB ..HHBBb ..HBBbn .HHBbbn .HBbn .BBbn BBbb Hbn bn]],
    head:[11,1,%w[
      ..B......B
      ..Db.....Db
      ...HbHHHH.Hb
      ...bBBHHHHHB
      ...BHHHBBHHHB
      ..BHHHBPBHPPB
      .HHbBBHPEPPEP
      ...bBBbpEPPEP
      ....BbnBPPpp
    ]],
    coat:[12,10,%w[
      ..bHHBHBWHb
      ..HBbWHnnnB
      .HBHHBbDbbB
      .BHHBnbbDbB
      BbHBbHBWHBb
    ]],
    foot:'n', accent:'B'
  },
  'claude'=>{
    tail:nil,
    hair:[8,5,%w[.....BHB ....HHBb ....HBBb ...HBBbb ...BBBbb ..HBBbbn .HBBbbn .BBbbn BBbbn bbn]],
    head:[11,1,%w[
      ........
      .....BBBBB
      ...YBHHHHBB
      ..YAYBBBBHBB
      .n.YBBBBBHBBB
      .nnBBBBPnBPnP
      n..bBBbPEPPEP
      ....bBbpEPPEP
      ....bBbnPPPP
    ]],
    coat:[12,10,%w[
      ..nWnnWnnb
      .nnnYJWnJW
      .YnnnJnnnb
      nnnwwWwWWw
      nYwWWWwWWw
    ]],
    foot:'n', accent:'Y'
  },
  'gemini'=>{
    tail:[3,7,%w[
      .ttt
      tuuDD
      u..DB
      ...BB
      ...bB
      ....bHB
      .....bBBbBb
      .......bbb
    ]],
    hair:[9,5,%w[....HBb ...BBBb. ...BBbD ..HBDDb ..BDDDb .DBDtt ..Dtu utu.u .u]],
    head:[11,1,%w[
      ...B.......B
      ...Bt.....tB
      ...BttBBHttB
      ...bBHHHHBBB
      ..TBBBHBBBHHB
      .TRTBBBPHBPPB
      ..TDBBBPEPPEP
      ...bDDtpIPPIP
      ....DuDnPPrp
    ]],
    coat:[13,10,%w[
      ..nbWnWnn
      .nbBnTnbb
      .wbnTTTbn
      .nBBbTBBbn
      .bbWnWnWbb
    ]],
    foot:'w', accent:'T'
  }
}.freeze
