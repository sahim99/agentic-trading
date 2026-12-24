"use client";
import {usePathname} from "next/navigation";
import MarketIntelligence from "../../components/market-intelligence";
export default function IntelligenceLayout({children}){
 const path=usePathname().replace(/\/$/,"");
 if(path==="/intelligence/orderflow")return children;
 return <><MarketIntelligence/>{children}</>;
}
