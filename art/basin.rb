# DeepSeek's inverted, rolled-rim steel basin. The flat foot is the top edge.
# The bright vertical stripe sits on the right wall as in gj-meme-1069.png.
module Basin
  ADULT = %w[
    ...mMMMMMMMRm...
    ..mqqmmMRRRMMm..
    ..qmmqmmMRRMmq..
    .qqmqmmmMRRMmmq.
    mMMmMMMMMRRRMMMm
  ].freeze
  SMALL = %w[
    ...mMMMMRMm...
    ..mqmmMRRMqm..
    .qqmqmmMRMMmq.
    mMMmMMMMRRMMMm
  ].freeze
  HAND = %w[
    mMRMMMMRRRMMm
    .qmmmqmmMRMm.
    ..qmmqmmMRm..
    ...mMMMMMm...
  ].freeze
  GROUND = %w[
    ..mMMMMMm..
    .qmqmmRRMM.
    .qmmqmMRMq.
    mMMmmMMRRMM
  ].freeze
  def self.helmet(small)
    small ? SMALL : ADULT
  end

  # The same broad profile is seen edge-on as the basin flips, then rocks
  # on the rim once. Coordinates include a one-pixel margin for the outline.
  def self.flight(index, small)
    case index
    when 1 then [16,small ? 3 : 1,helmet(small)]
    when 2 then [21,small ? 4 : 2,%w[.....Mm ....MRM ...MRmm ..MRMqm .MRMmqm mRmmqm. qmmMm.. mmMm... .Mm....]]
    when 3 then [19,small ? 7 : 5,HAND]
    when 4 then [20,8,%w[.MRMMMmmm... .mMRRMMMMRMM ..qmMRMMmmq. ...qmmmmmm.. ....mMm.....]]
    when 5 then [20,11,%w[..mMMmm..... .mqMRRMMm... .mMMMRRMMmmm mMmmMMMMRMMm ..qq........]]
    when 6 then [21,12,GROUND]
    when 7 then [20,9,GROUND]
    end
  end
end
