export default function MessageBubble({ text }) {
  return (
    <div className="flex justify-end">
      <div className="bg-base-200 border border-base-300 rounded-2xl px-4 py-2.5 max-w-[75%] text-sm text-base-content">
        {text}
      </div>
    </div>
  );
}
