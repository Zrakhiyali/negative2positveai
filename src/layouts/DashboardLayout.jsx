
import Sidebar from "../components/Sidebar";
import Header from "../components/Header";
import { Outlet } from "react-router-dom";

function DashboardLayout() {
  return (
    <div className="">

  
    

      
          <Outlet />
     

    </div>
  );
}

export default DashboardLayout;
