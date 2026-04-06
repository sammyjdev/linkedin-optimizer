// BooleanSimulation.jsx — Table of simulated recruiter boolean searches
const BooleanSimulation = ({ items }) => {
  if (!items || items.length === 0) {
    return (
      <div className='text-gray-400 text-sm text-center py-8'>
        No boolean search simulation data available.
      </div>
    );
  }

  return (
    <div className='bg-white border border-gray-200 rounded-xl shadow-sm overflow-hidden'>
      <table className='w-full text-sm'>
        <thead>
          <tr className='bg-gray-50 border-b border-gray-200'>
            <th className='text-left px-4 py-3 font-semibold text-gray-600'>
              Search Query
            </th>
            <th className='text-center px-4 py-3 font-semibold text-gray-600 w-24'>
              Found?
            </th>
            <th className='text-left px-4 py-3 font-semibold text-gray-600'>
              Reason
            </th>
          </tr>
        </thead>
        <tbody>
          {items.map((item, i) => (
            <tr
              key={i}
              className={`border-b border-gray-100 ${item.found ? 'bool-found' : 'bool-missing'}`}
            >
              <td className='px-4 py-3 font-mono text-xs'>{item.query}</td>
              <td className='px-4 py-3 text-center text-lg'>
                {item.found ? '✅' : '❌'}
              </td>
              <td className='px-4 py-3 text-gray-600'>{item.reason}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
