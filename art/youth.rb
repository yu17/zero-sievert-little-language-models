# Youths have independently drawn heads, tails and coats. The 34x17 frame and
# floor are the same as the adults so changing age requires no origin change.
YOUTH = {
  'deepseek'=>{
    tail:[6,9,%w[b...B bBbBb ..Db ..DBb ...DBbb .....nn]],
    hair:[12,9,%w[..BBb ..Bbb .BbBn BBbn Hb]],
    head:[12,4,%w[
      ....mRRMM
      ...mMRRMMm
      ..mRRMMmMMm
      .bBBBHBBBBB
      bHBbBBPBPPB
      .bHbBPEPPEb
      ...bbpEPPEb
      ....nbPPpp
    ]],
    bare:[12,4,%w[....Bb .....BWwWw ...WwBHHBw]],
    coat:[14,12,%w[.nBWwWn .nWWWWbn nwWWwWwn]],
    foot:'n'
  },
  'gpt'=>{
    tail:[6,12,%w[bB.. Bb.bBBb .bBBHbB .nDbDbnb]],
    wing:[7,8,%w[...b .bBD bBbDn DD.Dn]],
    hair:[11,9,%w[..HHB .HBBb .HBbn BBbn Bbn b]],
    head:[12,4,%w[
      ..B.....B
      ..DbHHHHDb
      ...BHHHHHB
      ..BHHBHHBHB
      .HHHBHPBPPB
      .BbBHPEPPEB
      ...BBpEPPEb
      ....nbPPpp
    ]],
    coat:[13,12,%w[.BHHWHHb .HHBnbbBb bBHBbWHBb]],
    foot:'n'
  },
  'claude'=>{
    tail:nil,
    hair:[11,9,%w[..BHB ..BBb .HBBb .BBbn BBb bbn]],
    head:[12,4,%w[
      ........
      ....BBBBB
      ..YBHHHHBb
      .YAYBBBBHHB
      .nYBBBPBPPB
      nn.bBPEPPEB
      ...bBpEPPEb
      ....nbPPpp
    ]],
    coat:[14,12,%w[.nnWnWn nYnJWWb. nwWWwWWw]],
    foot:'n'
  },
  'gemini'=>{
    tail:[6,9,%w[.ttD uuDB ..BB ..bB ...bHBbb .....bbb]],
    hair:[11,8,%w[..HBb .BBBb .BDDb DDDtu .ut .u]],
    head:[12,4,%w[
      ..B......B
      ..BtBBBttB
      ..BHBBBHHB
      .TBBHHBBBBB
      TRTDBBPBPPB
      .TbDBPEPPEB
      ..DDtpIPPIb
      ...uuDPPrp
    ]],
    coat:[14,12,%w[.nbWnWn .bBTBbb bWnWnWbb]],
    foot:'w'
  }
}.freeze
