import { useState } from 'react'
import Navbar from './components/Navbar'
import MobileMenu from './components/MobileMenu'
import LoginPage from './components/LoginPage'
import './index.css'

function App() {
  const [open, setOpen] = useState(false);

  return (
    <div>
      <Navbar open={open} setOpen={setOpen} />
      <MobileMenu open={open} />
      <LoginPage />
    </div>
  )
};

export default App
