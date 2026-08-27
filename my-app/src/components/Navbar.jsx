


function Navbar({ open, setOpen }) {
  return (
    <div className="flex justify-between items-center h-12 bg-slate-900 text-slate-50 px-4">
      <div className="font-bold text-pink-200">Pinky Bank</div>
      {/* Desktop Nav */}
      <div className="hidden sm:flex gap-2 text-sm">
        <span>Log In</span>
        <span>About</span>
        <span>Contact</span>
      </div>
      <button className="text-xl cursor-pointer sm:hidden" onClick={() => setOpen(prev => !prev)}>=</button>
    </div>
  )
}

export default Navbar
