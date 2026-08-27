function MobileMenu({ open }) {
  return (
    open && (
      <div className="flex flex-col gap-2 bg-slate-900 text-white item-center p-4 sm:hidden">
        <span>Log In</span>
        <span>About</span>
        <span>Contact</span>
      </div>
    )
  )
}

export default MobileMenu
