import asyncio
from playwright.async_api import async_playwright, Page, BrowserContext
from typing import Dict, Any, List, Optional
from config import BROWSER_TIMEOUT, HEADLESS

async def check_snbp_result(
    reg_number: str, 
    dob: str, 
    mirrors: List[str]
) -> Dict[str, Any]:
    """Automates checking SNBP results across a list of mirrors."""
    
    # Split DOB (DD-MM-YYYY)
    try:
        day, month, year = dob.split("-")
    except ValueError:
        return {"success": False, "error": "Invalid DOB format."}

    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=HEADLESS)
        
        last_error = "Unknown error"
        
        # Try mirrors one by one
        for url in mirrors:
            context = await browser.new_context()
            page = await context.new_page()
            page.set_default_timeout(BROWSER_TIMEOUT)
            
            try:
                print(f"Attempting mirror: {url}")
                await page.goto(url, wait_until="networkidle")
                
                # 1. Fill Registration Number
                # Try finding by placeholder or label
                reg_input = await page.wait_for_selector('input[placeholder*="Pendaftaran"], input[name*="nomor"], input[id*="reg"]', timeout=5000)
                await reg_input.fill(reg_number)
                
                # 2. Fill DOB
                # Often DD, MM, YYYY are separate inputs or a single grouped input
                # Try finding day/month/year inputs
                try:
                    # Generic strategy: look for inputs that might be day, month, year
                    day_input = await page.wait_for_selector('input[name*="tgl"], input[name*="day"], input[id*="day"]', timeout=2000)
                    month_input = await page.wait_for_selector('input[name*="bln"], input[name*="month"], input[id*="month"]', timeout=2000)
                    year_input = await page.wait_for_selector('input[name*="thn"], input[name*="year"], input[id*="year"]', timeout=2000)
                    
                    await day_input.fill(day)
                    await month_input.fill(month)
                    await year_input.fill(year)
                except:
                    # Fallback: maybe a single birthdate input?
                    try:
                        dob_input = await page.wait_for_selector('input[type="date"], input[name*="birth"], input[id*="birth"]', timeout=2000)
                        await dob_input.fill(f"{year}-{month}-{day}") # Standard date input format
                    except:
                        pass # Continue to click button if possible
                
                # 3. Click Submit
                submit_btn = await page.wait_for_selector('button:has-text("Lihat Hasil"), button[type="submit"], input[type="submit"]', timeout=2000)
                await submit_btn.click()
                
                # 4. Wait for results
                # We expect a change in the page content
                await page.wait_for_load_state("networkidle")
                
                # 5. Extract Results
                content = await page.content()
                lower_content = content.lower()
                
                result_data = {
                    "success": True,
                    "mirror": url,
                    "pass": False,
                    "university": "Unknown",
                    "program": "Unknown"
                }

                if "selamat" in lower_content or "diterima" in lower_content:
                    result_data["pass"] = True
                    # Attempt to extract Univ and Program
                    # This is high-level mock logic for result page parsing
                    try:
                        # Find university name
                        univ_elem = await page.query_selector("text=/Universitas|Institut|Politeknik/i")
                        if univ_elem:
                            result_data["university"] = await univ_elem.inner_text()
                        
                        # Find program name
                        prog_elem = await page.query_selector("text=/Program Studi|Prodi/i")
                        if prog_elem:
                            result_data["program"] = await prog_elem.inner_text()
                    except:
                        pass
                
                await context.close()
                return result_data

            except Exception as e:
                print(f"Mirror {url} failed: {str(e)}")
                last_error = str(e)
                await context.close()
                continue
        
        await browser.close()
        return {"success": False, "error": f"All mirrors failed. Last error: {last_error}"}

def format_result_message(reg_number: str, res: Dict[str, Any]) -> str:
    """Formats the extracted result into a pretty Telegram message."""
    if not res.get("success"):
        return f"❌ Error: {res.get('error')}\n\nPlease try again with another mirror or check /mirrors status."

    status_str = "✅ PASSED" if res["pass"] else "❌ NOT PASSED"
    response = (
        "🔎 SNBP 2026 Result\n\n"
        f"Registration: {reg_number}\n\n"
        f"Status: {status_str}\n"
    )
    
    if res["pass"]:
        response += f"\nUniversity: {res['university']}\n"
        response += f"Program: {res['program']}\n"
        response += "\n🎉 Congratulations on your achievement!"
    else:
        response += "\nDon't lose hope. There are still other pathways like SNBT or Mandiri!"

    return response
