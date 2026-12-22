# Center-facing breakdowns between the right and left facing heads. A turn
# moves the entire face inside a stationary shoulder line. The body keeps
# its world-facing direction so the player can still read the trick.
module Turn
  FRONT = {
    'deepseek'=>%w[.bHBBHPBBPHBBHb ...bBPEPPPEPBb ...bbpEPPPEpbb .....bPPPPP],
    'gpt'=>%w[...BHHBPBHPPBHH ..HBHPEPPPEPHHb ...BBpEPPPEpBb .....bPPPPP],
    'claude'=>%w[..nnBBPPBPPPBb ..nBBPEPPPEPBb ...bBpEPPPEpBb .....nPPPPP],
    'gemini'=>%w[..TRTBBPHBPPBB ..TDBPEPPPEPBb ...DtpEPPPEptD .....DPPrPP]
  }.freeze
  SMALL_FRONT = {
    'deepseek'=>%w[bHBBBPBPPBBHb .bHBPEPPPEBHb ..bbpEPPPEpb ....bPPPP],
    'gpt'=>%w[.HHHBPBHPPHHB .BbHPEPPPEBHb ..BBpEPPPEpb ....bPPPP],
    'claude'=>%w[.nYBBPBPPBbb nnbBPEPPPEBBb ..bBpEPPPEpb ....bPPPP],
    'gemini'=>%w[TRTDBPBPPBBb .TbDPEPPPEBDb ..DtpEPPPEpt ....DPPrP]
  }.freeze
  def face(dx,dy,blink,bare,turn=:right)
    x,y,rows=@piece[:head]
    rows=rows.dup
    rows[-4,4]=(@small ? SMALL_FRONT : FRONT).fetch(@name) if turn==:center
    rows.each_with_index do |r,j|
      next if @name=='deepseek' && !bare && j<Basin.helmet(@small).length
      row=r.chars.map.with_index do |c,k|
        next c unless c=='E' || c=='I'
        low=j>0 && rows[j-1][k]=='E'
        if blink
          low ? 'K' : 'P'
        elsif low && @name=='gemini'
          k<(@small ? 7 : 9) ? 'u' : 'l'
        else
          low ? 'I' : 'E'
        end
      end.join
      left=turn==:left
      ox=left ? 36-(x+row.size-1) : x
      layer([ox,y+j,[left ? row.reverse : row]],dx,dy)
    end
    if @name=='deepseek' && !bare
      layer([@small ? 12 : 11,y,Basin.helmet(@small)],dx,dy)
    end
  end
end
