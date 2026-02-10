# truebooks_gui.py - TrueBooks 대사전 검색 자동화 GUI 프로그램
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import Select
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import threading
import time
from datetime import datetime

class TrueBooksGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TrueBooks 대사전 검색 자동화")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # 변수
        self.is_running = False
        self.driver = None
        self.results = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """UI 구성"""
        
        # 타이틀
        title_frame = tk.Frame(self.root, bg="#2563eb", height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame, 
            text="📚 TrueBooks 대사전 검색 자동화",
            font=("맑은 고딕", 20, "bold"),
            bg="#2563eb",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # 메인 컨테이너
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 입력 섹션
        input_frame = tk.LabelFrame(main_frame, text="📝 단어 입력", font=("맑은 고딕", 12, "bold"), padx=10, pady=10)
        input_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 입력 방식 선택
        method_frame = tk.Frame(input_frame)
        method_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(method_frame, text="입력 방식:", font=("맑은 고딕", 10)).pack(side=tk.LEFT, padx=(0, 10))
        
        self.input_method = tk.StringVar(value="manual")
        tk.Radiobutton(method_frame, text="직접 입력", variable=self.input_method, value="manual", 
                      command=self.toggle_input_method, font=("맑은 고딕", 10)).pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(method_frame, text="파일 업로드", variable=self.input_method, value="file",
                      command=self.toggle_input_method, font=("맑은 고딕", 10)).pack(side=tk.LEFT, padx=5)
        
        # 직접 입력 영역
        self.manual_frame = tk.Frame(input_frame)
        self.manual_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(self.manual_frame, text="단어를 입력하세요 (한 줄에 하나씩):", 
                font=("맑은 고딕", 10)).pack(anchor=tk.W, pady=(0, 5))
        
        self.text_input = scrolledtext.ScrolledText(self.manual_frame, height=8, font=("맑은 고딕", 10))
        self.text_input.pack(fill=tk.BOTH, expand=True)
        self.text_input.insert("1.0", "하늘부모님\n사랑\n희망\n평화")
        
        # 파일 업로드 영역
        self.file_frame = tk.Frame(input_frame)
        
        tk.Label(self.file_frame, text="파일 선택:", font=("맑은 고딕", 10)).pack(anchor=tk.W, pady=(0, 5))
        
        file_select_frame = tk.Frame(self.file_frame)
        file_select_frame.pack(fill=tk.X)
        
        self.file_path_var = tk.StringVar(value="선택된 파일 없음")
        tk.Entry(file_select_frame, textvariable=self.file_path_var, state="readonly", 
                font=("맑은 고딕", 9)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Button(file_select_frame, text="파일 선택", command=self.select_file,
                 font=("맑은 고딕", 9), bg="#e5e7eb").pack(side=tk.LEFT)
        
        # 설정 섹션
        settings_frame = tk.LabelFrame(main_frame, text="⚙️ 설정", font=("맑은 고딕", 12, "bold"), padx=10, pady=10)
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        settings_grid = tk.Frame(settings_frame)
        settings_grid.pack(fill=tk.X)
        
        tk.Label(settings_grid, text="검색 간 대기 시간 (초):", font=("맑은 고딕", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.delay_var = tk.StringVar(value="3")
        tk.Spinbox(settings_grid, from_=1, to=10, textvariable=self.delay_var, width=10, 
                  font=("맑은 고딕", 10)).grid(row=0, column=1, sticky=tk.W, padx=10)
        
        self.headless_var = tk.BooleanVar(value=False)
        tk.Checkbutton(settings_grid, text="백그라운드 실행 (브라우저 숨기기)", 
                      variable=self.headless_var, font=("맑은 고딕", 10)).grid(row=0, column=2, sticky=tk.W, padx=20)
        
        # 실행 버튼
        button_frame = tk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.start_button = tk.Button(button_frame, text="▶️ 검색 시작", command=self.start_search,
                                      font=("맑은 고딕", 12, "bold"), bg="#10b981", fg="white",
                                      height=2, cursor="hand2")
        self.start_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.stop_button = tk.Button(button_frame, text="⏹️ 중지", command=self.stop_search,
                                     font=("맑은 고딕", 12, "bold"), bg="#ef4444", fg="white",
                                     height=2, state=tk.DISABLED, cursor="hand2")
        self.stop_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.export_button = tk.Button(button_frame, text="💾 CSV 저장", command=self.export_csv,
                                       font=("맑은 고딕", 12, "bold"), bg="#8b5cf6", fg="white",
                                       height=2, state=tk.DISABLED, cursor="hand2")
        self.export_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # 진행 상황
        progress_frame = tk.LabelFrame(main_frame, text="📊 진행 상황", font=("맑은 고딕", 12, "bold"), padx=10, pady=10)
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress_var = tk.StringVar(value="대기 중...")
        tk.Label(progress_frame, textvariable=self.progress_var, font=("맑은 고딕", 10)).pack(anchor=tk.W)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate')
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        
        # 로그 섹션
        log_frame = tk.LabelFrame(main_frame, text="📋 실행 로그", font=("맑은 고딕", 12, "bold"), padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, font=("맑은 고딕", 9), 
                                                  bg="#f9fafb", state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # 상태바
        self.status_var = tk.StringVar(value="준비됨")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, 
                             anchor=tk.W, font=("맑은 고딕", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def toggle_input_method(self):
        """입력 방식 전환"""
        if self.input_method.get() == "manual":
            self.file_frame.pack_forget()
            self.manual_frame.pack(fill=tk.BOTH, expand=True)
        else:
            self.manual_frame.pack_forget()
            self.file_frame.pack(fill=tk.BOTH, expand=True)
    
    def select_file(self):
        """파일 선택"""
        filename = filedialog.askopenfilename(
            title="단어 목록 파일 선택",
            filetypes=[("텍스트 파일", "*.txt"), ("CSV 파일", "*.csv"), ("모든 파일", "*.*")]
        )
        if filename:
            self.file_path_var.set(filename)
            self.log(f"파일 선택: {filename}")
    
    def log(self, message):
        """로그 추가"""
        self.log_text.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update()
    
    def get_words(self):
        """입력된 단어 가져오기"""
        if self.input_method.get() == "manual":
            text = self.text_input.get("1.0", tk.END)
            words = [w.strip() for w in text.split('\n') if w.strip()]
            return words
        else:
            file_path = self.file_path_var.get()
            if file_path == "선택된 파일 없음":
                return []
            
            try:
                if file_path.endswith('.csv'):
                    df = pd.read_csv(file_path, encoding='utf-8-sig')
                    words = df.iloc[:, 0].astype(str).str.strip().tolist()
                else:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        words = [line.strip() for line in f if line.strip()]
                return words
            except Exception as e:
                self.log(f"❌ 파일 읽기 오류: {e}")
                return []
    
    def start_search(self):
        """검색 시작"""
        words = self.get_words()
        
        if not words:
            messagebox.showwarning("경고", "단어를 입력하거나 파일을 선택해주세요!")
            return
        
        self.is_running = True
        self.results = []
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.export_button.config(state=tk.DISABLED)
        
        # 별도 스레드에서 실행
        thread = threading.Thread(target=self.run_search, args=(words,), daemon=True)
        thread.start()
    
    def stop_search(self):
        """검색 중지"""
        self.is_running = False
        self.log("⏹️ 사용자가 중지를 요청했습니다...")
        self.status_var.set("중지 중...")
    
    def run_search(self, words):
        """검색 실행 (별도 스레드)"""
        try:
            self.log(f"🚀 검색 시작: 총 {len(words)}개 단어")
            self.status_var.set(f"검색 중... (0/{len(words)})")
            
            # Chrome 드라이버 초기화
            self.log("🌐 Chrome 브라우저 초기화 중...")
            options = webdriver.ChromeOptions()
            if self.headless_var.get():
                options.add_argument('--headless')
                self.log("   (백그라운드 모드)")
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.maximize_window()
            self.log("✅ 브라우저 준비 완료\n")
            
            delay = int(self.delay_var.get())
            
            for i, word in enumerate(words):
                if not self.is_running:
                    break
                
                # 진행률 업데이트
                progress = int((i / len(words)) * 100)
                self.progress_bar['value'] = progress
                self.progress_var.set(f"진행 중: {i+1}/{len(words)} ({progress}%)")
                self.status_var.set(f"검색 중... ({i+1}/{len(words)})")
                
                self.log(f"[{i+1}/{len(words)}] 🔍 검색: {word}")
                
                try:
                    # 검색 실행
                    result = self.search_word(word)
                    self.results.append(result)
                    
                    if result['상태'] == '성공':
                        self.log(f"   ✅ 성공: {result['URL']}")
                    elif result['상태'] == '부분일치':
                        self.log(f"   ⚠️ 부분 일치: {result['URL']}")
                    else:
                        self.log(f"   ❌ 실패: {result['비고']}")
                    
                except Exception as e:
                    self.log(f"   ❌ 오류: {e}")
                    self.results.append({'단어': word, '상태': '오류', 'URL': '', '비고': str(e)})
                
                # 대기
                if i < len(words) - 1 and self.is_running:
                    self.log(f"   ⏳ {delay}초 대기...\n")
                    time.sleep(delay)
            
            # 완료
            self.progress_bar['value'] = 100
            self.progress_var.set(f"완료: {len(words)}/{len(words)} (100%)")
            
            success_count = sum(1 for r in self.results if r['상태'] in ['성공', '부분일치'])
            self.log(f"\n{'='*50}")
            self.log(f"✨ 검색 완료!")
            self.log(f"📊 성공: {success_count}/{len(words)}")
            self.log(f"{'='*50}")
            
            self.status_var.set(f"완료 - 성공: {success_count}/{len(words)}")
            self.export_button.config(state=tk.NORMAL)
            
            messagebox.showinfo("완료", f"검색이 완료되었습니다!\n\n성공: {success_count}/{len(words)}")
            
        except Exception as e:
            self.log(f"❌ 치명적 오류: {e}")
            messagebox.showerror("오류", f"오류가 발생했습니다:\n{e}")
        
        finally:
            if self.driver:
                self.log("🔒 브라우저 종료 중...")
                self.driver.quit()
                self.driver = None
            
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.is_running = False
    
    def search_word(self, word):
        """단어 검색"""
        BASE_URL = "https://truebooks.net/kr/service/service_03.php"
        
        # 사이트 접속
        self.driver.get(BASE_URL)
        time.sleep(2)
        
        # 검색 옵션 선택
        try:
            search_option = Select(self.driver.find_element(By.NAME, "search_item"))
            search_option.select_by_value("subject")
        except:
            pass
        
        # 검색어 입력
        search_box = self.driver.find_element(By.NAME, "search_order")
        search_box.clear()
        search_box.send_keys(word)
        
        # 검색 실행
        search_btn = self.driver.find_element(By.CLASS_NAME, "bbs-search-btn")
        search_btn.click()
        time.sleep(3)
        
        # 결과 찾기
        links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='bgu=view']")
        
        exact_match = None
        partial_matches = []
        
        for link in links:
            try:
                title = link.find_element(By.CSS_SELECTOR, "h3.tit").text.strip()
                
                if title == word:
                    exact_match = link
                    break
                elif word in title:
                    partial_matches.append(link)
            except:
                continue
        
        # 결과 선택
        if exact_match:
            exact_match.click()
            time.sleep(2)
            url = self.driver.current_url
            return {'단어': word, '상태': '성공', 'URL': url, '비고': '정확 일치'}
        elif partial_matches:
            partial_matches[0].click()
            time.sleep(2)
            url = self.driver.current_url
            return {'단어': word, '상태': '부분일치', 'URL': url, '비고': '부분 일치'}
        else:
            return {'단어': word, '상태': '실패', 'URL': '', '비고': '결과 없음'}
    
    def export_csv(self):
        """CSV 저장"""
        if not self.results:
            messagebox.showwarning("경고", "저장할 결과가 없습니다!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV 파일", "*.csv"), ("모든 파일", "*.*")],
            initialfile=f"truebooks_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if filename:
            try:
                df = pd.DataFrame(self.results)
                df.to_csv(filename, index=False, encoding='utf-8-sig')
                self.log(f"💾 저장 완료: {filename}")
                messagebox.showinfo("저장 완료", f"결과가 저장되었습니다:\n{filename}")
            except Exception as e:
                self.log(f"❌ 저장 오류: {e}")
                messagebox.showerror("오류", f"저장 중 오류가 발생했습니다:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TrueBooksGUI(root)
    root.mainloop()