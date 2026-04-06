// KeywordCloud.jsx — Three-column keyword gap analysis
const KeywordCloud = ({ marketKeywords }) => {
  const { present_in_profile, missing_high_value, recommended_additions } =
    marketKeywords;

  const Chips = ({ items, chipClass, emptyMsg }) =>
    items.length === 0 ? (
      <span className='text-xs text-gray-400'>{emptyMsg}</span>
    ) : (
      <div className='flex flex-wrap gap-1.5'>
        {items.map((kw, i) => (
          <span
            key={i}
            className={`text-xs px-2 py-1 rounded-full font-medium ${chipClass}`}
          >
            {kw}
          </span>
        ))}
      </div>
    );

  return (
    <div className='space-y-5'>
      <div className='bg-white border border-gray-200 rounded-xl shadow-sm p-5'>
        <h3 className='text-sm font-semibold text-green-700 mb-3'>
          ✅ Already in your profile ({present_in_profile.length})
        </h3>
        <Chips
          items={present_in_profile}
          chipClass='chip-present'
          emptyMsg='None detected'
        />
      </div>

      <div className='bg-white border border-gray-200 rounded-xl shadow-sm p-5'>
        <h3 className='text-sm font-semibold text-red-600 mb-3'>
          ❌ High-value keywords missing ({missing_high_value.length})
        </h3>
        <Chips
          items={missing_high_value}
          chipClass='chip-missing'
          emptyMsg='None — great job!'
        />
      </div>

      <div className='bg-white border border-gray-200 rounded-xl shadow-sm p-5'>
        <h3 className='text-sm font-semibold text-blue-700 mb-3'>
          💡 Recommended additions ({recommended_additions.length})
        </h3>
        <Chips
          items={recommended_additions}
          chipClass='chip-recommended'
          emptyMsg='No additional recommendations'
        />
      </div>
    </div>
  );
};
