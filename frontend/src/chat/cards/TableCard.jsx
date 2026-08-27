export default function TableCard({ columns, rows }) {
  return (
    <div className="overflow-x-auto rounded-lg border border-base-300 mb-3">
      <table className="table table-sm">
        <thead>
          <tr className="bg-base-200">
            {columns.map((c) => (
              <th key={c} className="text-xs font-medium text-base-content/60">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i}>
              {row.map((cell, j) => (
                <td key={j} className="text-sm">
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
