# The game explicitly indexes an eight-cell strip. Cells 1..6 are used
# three times, flipping the second pass. Cell 7 is the landing.
module Roll
  def tumble(index)
    # Build a single tucked figure in its own coordinate space. Fold the
    # hair/tail against the body, keeping the signature head and costume.
    face(0,0,true,false)
    layer([13,10+2*@a,%w[.bBnnWw. bBnbWwP. .nnnWwP.]],0,0)
    layer([13,10+2*@a,@piece[:coat][2].first(3)])
    layer([15,12+2*@a,["PP..PP",".#{@piece[:foot]}K.#{@piece[:foot]}K"]])
    layer([12,9+2*@a,%w[.b BB .b]]) unless @name=='claude'
    source=@ink
    @ink={} # Only transformed samples may appear in the output.
    x0,x1=source.keys.map(&:first).minmax
    y0,y1=source.keys.map(&:last).minmax
    cx=(x0+x1)/2.0
    cy=(y0+y1)/2.0
    # Inverse sample the discrete grid to avoid holes at diagonal angles.
    angle=(index-1)*Math::PI/3
    c=Math.cos(angle)
    s=Math.sin(angle)
    rotated={}
    (-11..11).each do |v|
      (-11..11).each do |u|
        pixel=source[[(cx+c*u+s*v).round,(cy-s*u+c*v).round]]
        rotated[[u,v]]=pixel if pixel
      end
    end
    # Some horns reach a row farther on a diagonal. Preserve every column
    # and compress the occupied height only when it exceeds the cell.
    top,bottom=rotated.keys.map(&:last).minmax
    scale=[14.0/(bottom-top),1].min
    rotated.each{|(u,v),p| @ink[[17+u,15-((bottom-v)*scale).round]]=p }
  end
end
