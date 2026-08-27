function BrandHeader() {
  return (
    <div className="flex flex-col items-center gap-2 mb-8">
      <div className="h-10 w-10 rounded-lg bg-pink-200 flex items-center justify-center text-navy font-bold">
        B
      </div>
      <h1 className="text-xl font-semibold text-slate-100">BankApp</h1>
      <p className="text-sm text-slate-400">Sign in to manage your accounts</p>
    </div>
  );
}

export default BrandHeader;
