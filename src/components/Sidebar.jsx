
import {
  Image,
  LayoutDashboard,
  History,
  Settings,
  HelpCircle,
  Film
} from "lucide-react";
import { NavLink } from "react-router-dom";
function Sidebar() {
  return (
    <aside className="sidebar">

      <div className="logo">
        <Film size={28} />
        <span>FilmRestore</span>
      </div>

      <div className="menu-title">فضای کاری</div>

      <nav>
        <NavLink to="/" >
        <a className="menu-item active">
          <LayoutDashboard size={19} />
          داشبورد
        </a></NavLink>
      <NavLink to="" >
        <a className="menu-item">
          <Image size={19} />
        ترمیم تصاویر
        </a></NavLink>
      <NavLink to="/history" >
        <a className="menu-item">
          <History size={19} />
          تاریخچه
        </a></NavLink>
      </nav>
    
      <div className="menu-title">**تنظیمات**</div>

      <nav>
              <NavLink to="/settings" >
        <a className="menu-item">
          <Settings size={19} />
          تنظیمات
        </a></NavLink>
      <NavLink to="" >
        <a className="menu-item">
          <HelpCircle size={19} />
        مرکز راهنما
        </a></NavLink>
      </nav>

      <div className="sidebar-footer">
        <div className="avatar">
          
        </div>
        <div>
          <strong>فیلم‌ریستور AI</strong>
          <small>سامانه هوشمند بازسازی و ترمیم تصاویر قدیمی</small>
        </div>
      </div>

    </aside>
  );
}

export default Sidebar;
