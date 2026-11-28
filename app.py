import html
import re
from datetime import date, datetime, timedelta
import math
import streamlit as st
import os
import uuid
# ==================== 1. Security (Fixed) ====================
KEY_FILE = "license.key"

def get_machine_id():
    return hex(uuid.getnode())

def generate_password(mid):
    # مطابقة تامة لمنطق أداة فك الحماية الثابتة
    digits = ''.join(filter(str.isdigit, mid))
    if not digits: 
        try:
            digits = str(int(mid, 16))
        except:
            return "Error"
    num = int(digits)
    result = round(abs(num / 2 * 3.14))
    return str(result)[:6]

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = os.path.exists(KEY_FILE)

if not st.session_state['authenticated']:
    st.set_page_config(page_title="Security", layout="centered")
    st.title("Security Activation - Ask the programmer for your password")
    st.warning("Send your Machine ID to programmer email : mulham81ahmed@gmail.com ")

    mid = get_machine_id()
    st.info(f"Machine ID: {mid}")
    pwd = st.text_input("Enter Activation Key:", type="password")
    
    if st.button("Activate"):
        if pwd == generate_password(mid):
            with open(KEY_FILE, "w") as f: 
                f.write(pwd)
            st.session_state['authenticated'] = True
            st.rerun()
        else:
            st.error("Invalid Activation Key.")
            
    st.stop()


def show_html(content, height=900):
    """عرض صفحة HTML داخل الواجهة (مع بديل احتياطي)."""
    try:
        st.iframe(content, height=height)
    except Exception:
        st.iframe(content, height=height)


# ==========================================
# جدول الحروف الأبجدية الكامل (الجمل الكبير)
# ==========================================
ABJAD_DICT = {
    'ا': 1, 'أ': 1, 'إ': 1, 'آ': 1, 'ء': 1,
    'ب': 2,
    'ج': 3,
    'د': 4,
    'ه': 5, 'ة': 5,
    'و': 6,
    'ز': 7,
    'ح': 8,
    'ط': 9,
    'ي': 10, 'ى': 10,
    'ك': 20,
    'ل': 30,
    'م': 40,
    'ن': 50,
    'س': 60,
    'ع': 70,
    'ف': 80,
    'ص': 90,
    'ق': 100,
    'ر': 200,
    'ش': 300,
    'ت': 400,
    'ث': 500,
    'خ': 600,
    'ذ': 700,
    'ض': 800,
    'ظ': 900,
    'غ': 1000
}

ZODIAC_MAP = {
    1: 'الحمل',
    2: 'الثور',
    3: 'الجوزاء',
    4: 'السرطان',
    5: 'الأسد',
    6: 'العذراء',
    7: 'الميزان',
    8: 'العقرب',
    9: 'القوس',
    10: 'الجدي',
    11: 'الدلو',
    12: 'الحوت'
}

# قائمة المنازل القمرية الـ 28 التقليدية
LUNAR_MANSIONS = {
    1: "الشرطان", 2: "البطين", 3: "الثريا", 4: "الدبران", 5: "الهقعة", 6: "الهنعة", 7: "ذراع",
    8: "النثرة", 9: "الطرفة", 10: "الجبهة", 11: "الزبرة", 12: "الصرفة", 13: "العواء", 14: "السماك",
    15: "الغفر", 16: "زبانا", 17: "الإكليل", 18: "القلب", 19: "الشولة", 20: "النعائم", 21: "البلدة",
    22: "ذبح", 23: "سعد السعود", 24: "سعد الأخبية", 25: "سعد البلع", 26: "سعد الذابح", 27: "الفرغ المقدم", 28: "الفرغ المؤخر"
}


class MasterKarmicEngineWithAntardasha:

    # قاموس شرح معاني الطاقة المهيمنة (الـ 22 طاقة الكبرى لمصفوفة القدر)
    ENERGY_MEANINGS = {
        1: "الساحر: طاقة البدايات، الإرادة الصلبة، القدرة على الابتكار وتسيير الأمور بمهارة وقيادة ذاتية.",
        2: "الكاهنة: طاقة الحدس العميق، الأسرار، الحكمة الصامتة، والتأمل الباطني وقراءة ما بين السطور.",
        3: "الإمبراطورة: طاقة الخصوبة، الوفرة المادية، النمو، الرعاية، والاهتمام بالتفاصيل الأسرية والمهنية.",
        4: "الإمبراطور: طاقة السلطة، النظام، الاستقرار الهيكلي، البناء المؤسسي، والمسؤولية القيادية.",
        5: "الكاهن الأكبر: طاقة العلم، التقاليد، الإرشاد الروحي، التعليم، والالتزام بالمنظومة الأخلاقية.",
        6: "العاشقان: طاقة الاختيارات العاطفية، الشراكات، الانسجام، التناغم، وبحث القلب عن الجمال.",
        7: "العربة: طاقة الحركة، السفر، الإصرار، الانتصار على التحديات، والانتقال لمحطة حياتية أوسع.",
        8: "العدالة: طاقة التوازن، الكارما، الحقيقة المطلقة، والوضوح القانوني والإداري.",
        9: "الناسك: طاقة الحكمة العميقة، العزلة الاختيارية للنضج، البحث المعرفي، والاستنارة الداخلية.",
        10: "عجلة الحظ: طاقة التحولات القدرية، الفرص المفاجئة، وانفتاح أبواب الرزق وتغير الدورات للأفضل.",
        11: "القوة: طاقة الحيوية الجسدية العالية، الشجاعة، السيطرة على النفس، والقدرة الفائقة على التحمل.",
        12: "المصلوب: طاقة التضحية الواعية، رؤية الأمور من منظور معكوس، وتجاوز الابتلاءات بالصبر الروحي.",
        13: "الموت: طاقة التحول الجذري، التجدد الشامل، وإغلاق صفحات القديم لفتح آفاق متجددة.",
        14: "الاعتدال: طاقة التناغم، الصبر، الشفاء الذاتي، والامتزاج الهادئ والمتوازن للعناصر.",
        15: "الشيطان: طاقة مواجهة الإغراءات، كشف التعلقات المادية الخفية، والتحرر من القيود النفسية.",
        16: "البرج: طاقة الصدمات المفاجئة، هدم الهياكل غير الصالحة، وإعادة التأسيس على قواعد صحيحة.",
        17: "النجمة: طاقة الأمل، الإلهام المضيء، الشهرة، والتألق المستقبلي الواعد في الأفق.",
        18: "القمر: طاقة الخيال، الأوهام، الغموض، وتفعيل مواجهة المخاوف الكامنة في العقل الباطن.",
        19: "الشمس: طاقة السعادة المطلقة، الوضوح الإشعاعي، النجاح الجماهيري، والحيوية الكبرى.",
        20: "الحكم: طاقة البعث العائلي أو الشخصي، التحرر من قيود الماضي، واليقظة الكبرى.",
        21: "العالم: طاقة التوسع العالمي، الانفتاح على الثقافات والآفاق الكبرى، والكمال وتحقيق الغايات.",
        22: "الأحمق: طاقة الحرية المطلقة، البدايات العفوية النصف واعية، والمغامرة الجريئة بلا قيود.",
    }

    def __init__(self, first_name_part1, first_name_part2, mother_name_part1, mother_name_part2, is_first_composite, is_mother_composite, birth_date_str):
        self.p1 = first_name_part1.strip()
        self.p2 = first_name_part2.strip() if is_first_composite else ""
        self.m1 = mother_name_part1.strip()
        self.m2 = mother_name_part2.strip() if is_mother_composite else ""
        
        self.is_first_composite = is_first_composite
        self.is_mother_composite = is_mother_composite
        
        full_first = f"{self.p1} {self.p2}".strip()
        full_mother = f"{self.m1} {self.m2}".strip()
        self.full_display_name = f"{full_first} بن/بنت {full_mother}"
        self.first_name = self.p1  # للتوافق مع التقرير الشامل القديم
        
        self.birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d")
        self.day = self.birth_date.day
        self.month = self.birth_date.month
        self.year = self.birth_date.year

        # ثوابت الكواكب وتسلسلها الفيدي (Vimshottari Dasha Lords)
        self.dasha_lords = [
            "كيتو (Ketu - الجذور والكارما)",
            "الزهرة (Venus - العلاقات والرخاء)",
            "الشمس (Sun - الروح والقيادة)",
            "القمر (Moon - العقل والمشاعر)",
            "المريخ (Mars - الطاقة والصراع)",
            "راهو (Rahu - الشغف والتطور)",
            "المشترى (Jupiter - الحكمة والثروة)",
            "زحل (Saturn - العدالة والكارما الثقيلة)",
            "عطارد (Mercury - الفكر والاتصال)",
        ]
        self.dasha_years = [7, 20, 6, 10, 7, 18, 16, 19, 17]

    def _reduce_to_22(self, num):
        while num > 22:
            num = sum(int(digit) for digit in str(num))
        return 22 if num == 0 else num

    def calculate_matrix_of_destiny(self):
        p1 = self._reduce_to_22(self.day)  # زاوية اليوم (الشخصية)
        p2 = self._reduce_to_22(self.month)  # زاوية الشهر (الروحانيات)
        year_sum = sum(int(d) for d in str(self.year))
        p3 = self._reduce_to_22(year_sum)  # زاوية السنة (القدر)

        p4 = self._reduce_to_22(p1 + p2 + p3)  # الأرضية / الزاوية الرابعة
        center = self._reduce_to_22(p1 + p2 + p3 + p4)  # المركز (طاقة الروح الأساسية)

        money_line = self._reduce_to_22(p1 + p4 + center)
        love_line = self._reduce_to_22(p2 + p3 + center)
        health_line = self._reduce_to_22(p1 + p2 + center)

        return {
            "p1": p1,
            "p2": p2,
            "p3": p3,
            "p4": p4,
            "center": center,
            "money_line": money_line,
            "love_line": love_line,
            "health_line": health_line,
        }

    def calculate_name_value(self, name_part, is_composite_first_box=False):
        total = 0
        name_part = name_part.strip()
        if not name_part:
            return 0
        for i, char in enumerate(name_part):
            if char == 'ة' or char == 'ه':
                if is_composite_first_box and i == len(name_part) - 1:
                    total += 400
                else:
                    total += 5
            elif char in ABJAD_DICT:
                total += ABJAD_DICT[char]
        return total

    def reduce_to_12(self, number):
        while number > 12:
            number -= 12
        if number <= 0:
            number = ((number - 1) % 12) + 1
        return number

    def get_name_vibration(self):
        total_val = sum(ord(char.lower()) - 96 for char in self.first_name if char.isalpha())
        return (total_val % 22) or 22

    def calculate_jafr_esoteric_profile(self):
        val_part1 = self.calculate_name_value(self.p1, is_composite_first_box=self.is_first_composite)
        val_part2 = self.calculate_name_value(self.p2, is_composite_first_box=False) if self.is_first_composite else 0
        
        val_mother1 = self.calculate_name_value(self.m1, is_composite_first_box=self.is_mother_composite)
        val_mother2 = self.calculate_name_value(self.m2, is_composite_first_box=False) if self.is_mother_composite else 0
        
        val_first = val_part1 + val_part2
        val_mother = val_mother1 + val_mother2
        
        total_name_val = val_first + val_mother
        if total_name_val == 0:
            total_name_val = 45

        zodiac_index = self.reduce_to_12(total_name_val)
        zodiac_name = ZODIAC_MAP.get(zodiac_index, 'الحمل')
        
        deg_30 = (total_name_val % 30) or 30
        manzila_28 = (total_name_val % 28) or 28
        manzila_name = LUNAR_MANSIONS.get(manzila_28, "غير متوفرة")
        
        mod_4 = (total_name_val % 4) or 4

        elements = {1: "ناري (حار يابس)", 2: "ترابي (بارد يابس)", 3: "هوائي (حار رطب)", 4: "مائي (بارد رطب)"}
        dominant_element = elements[mod_4]
        
        missing_elements = {
            1: "مائي (تحتاج للهدوء والتأمل والابتعاد عن العصبية)",
            2: "هوائي (تحتاج لتنشيط التواصل الفكري والمرونة)",
            3: "ترابي (تحتاج للواقعية والاستقرار المادي)",
            4: "ناري (تحتاج لتحفيز الشجاعة والمبادرة والحماس)"
        }
        missing_element = missing_elements[mod_4]

        metals = {1: "الذهب والحديد", 2: "الفضة والبلاتين", 3: "النحاس الأصفر", 4: "الألماس والفضة الخالصة"}
        stones = {1: "الياقوت الأحمر والعقيق", 2: "الزمرد والزبرجد", 3: "الجمشت والتوْرمالين", 4: "اللؤلؤ والمرجان"}

        diseases = {
            1: "التهابات الدم، ارتفاع ضغط الدم، والصداع العصبي.",
            2: "مشاكل الجهاز الهضمي، القولون العصبي، وآلام المفاصل.",
            3: "اضطرابات الجهاز التنفسي، الحساسية، والأرق الذهني.",
            4: "الرطوبة في الجسم، ضعف المناعة، والتقلبات الهرمونية والنفسية."
        }
        
        foods = {
            1: "الخضار الورقية، الفواكه الطازجة، والتقليل من البهارات الحارة.",
            2: "الحبوب الكاملة، اللحوم المشوية، والتوابل الدافئة والعسل.",
            3: "السوائل الطبيعية، الأسماك، والأطعمة الغنية بالأوميغا 3.",
            4: "المكسرات، الزنجبيل، التمور، والقرفة."
        }

        return {
            "zodiac": zodiac_name,
            "degree": f"الدرجة {deg_30} من برج {zodiac_name}",
            "lunar_mansion": f"المنزلة رقم {manzila_28} ({manzila_name})",
            "element": dominant_element,
            "missing_element": missing_element,
            "total_val": total_name_val,
            "psychology": "طاقة نفسية عميقة، حدس قوي، قدرة عالية على قراءة النوايا، وتحليل الأمور بدقة.",
            "diseases": diseases[mod_4],
            "foods": foods[mod_4],
            "weather_effect": "يتأثر جسدياً بتغيرات الطقس والحرارة؛ الطقس المعتدل ينشط حيويته بينما الطقس الرطب البارد يسبب له الخمول.",
            "lucky_days": ["الأحد والخميس (طاقة للرزق)", "الإثنين والجمعة (للعلاقات والسلام)"],
            "metal_stone": f"المعدن: {metals[mod_4]} | الحجر الكريم: {stones[mod_4]}",
            "personality_type": "قيادي وإبداعي بطبعه، يفضل استقلالية القرار.",
            "social_relations": "علاقات اجتماعية منتقاة؛ يفضل القلة الصادقة على الكثرة.",
            "offspring": "طاقة إنجاب جيدة ومستقرة وفق الموازين العددية.",
            "business_fields": "التجارة الحرة، الإدارة، الاستشارات، التقنية، أو المشاريع الخاصة.",
            "money_flow": "تدفق مالي نشط يحتاج لضبط المصاريف والابتعاد عن الاستثمار العشوائي.",
            "evil_eye": "هالته عرضة أحياناً للعين والحسد لنجاحه وبروزه، وتحتاج لتحصين دوري.",
            "karmic_inheritance": "كارما موروثة تتعلق بالصبر والتضحية لأجل العائلة.",
            "spiritual_cure": "سورة البقرة، آية الكرسي، المعوذتان، وأسماء (يا حفيظ، يا سلام).",
            "locations": "المدن الساحلية المعتدلة والمدن الكبرى.",
            "wealth_period": "نعم، سيصبح ثرياً (وتبرز ثروته بوضوح في منتصف العمر وبعد الأربعينات).",
            "fame": "حضور كارزمي ملحوظ؛ قد يبلغ مرتبة الشهرة والتأثير الجماهيري.",
            "prison": "طاقة الحروف لا توحي بوجود أحكام قضائية سالبة للحرية.",
            "surgery": "احتمال خفيف لتدخل جراحي عارض، ولا توجد عمليات كبرى خطيرة.",
            "marriage": "زواج متوازن ومستقر في سن النضج (بين 25 و 30 عاماً)."
        }

    def calculate_vedic_nodes_and_moon(self):
        y, m, d = self.year, self.month, self.day
        if m <= 2:
            y -= 1
            m += 12
        A = y // 100
        B = 2 - A + (A // 4)
        jd = (
            int(365.25 * (y + 4716))
            + int(30.6001 * (m + 1))
            + d
            + B
            - 1524.5
        )

        T = (jd - 2451545.0) / 36525.0
        rahu_trop = (125.04452 - 1934.136261 * T + 0.0020708 * (T**2)) % 360
        ayanamsa = 23.85 + (self.year - 2000 + self.month / 12.0) * (50.27 / 3600.0)

        rahu_sidereal = (rahu_trop - ayanamsa) % 360
        ketu_sidereal = (rahu_sidereal + 180) % 360

        moon_approx = (218.316 + 13.176396 * (jd - 2451545.0)) % 360
        moon_sidereal = (moon_approx - ayanamsa) % 360

        vedic_signs = [
            "الحمل (Mesha)",
            "الثور (Vrishabha)",
            "الجوزاء (Mithuna)",
            "السرطان (Karka)",
            "الأسد (Simha)",
            "العذراء (Kanya)",
            "الميزان (Tula)",
            "العقرب (Vrischika)",
            "القوس (Dhanu)",
            "الجدي (Makara)",
            "الدلو (Kumbha)",
            "الحوت (Meena)",
        ]

        ketu_sign_idx = int(ketu_sidereal // 30)
        rahu_sign_idx = int(rahu_sidereal // 30)

        nakshatra_span = 360.0 / 27.0
        nakshatra_idx = int(moon_sidereal // nakshatra_span)
        ruler_idx = nakshatra_idx % 9

        return {
            "ketu_sign": vedic_signs[ketu_sign_idx],
            "rahu_sign": vedic_signs[rahu_sign_idx],
            "ruler_index": ruler_idx,
            "init_ruler": self.dasha_lords[ruler_idx],
        }

    def generate_detailed_timeline_with_antardasha(self):
        vedic = self.calculate_vedic_nodes_and_moon()
        r_idx = vedic["ruler_index"]

        timeline = []
        current_maha_date = self.birth_date

        for i in range(9):
            maha_idx = (r_idx + i) % 9
            maha_planet = self.dasha_lords[maha_idx]
            maha_years = self.dasha_years[maha_idx]
            maha_end_date = current_maha_date + timedelta(
                days=maha_years * 365.25
            )

            antardashas = []
            curr_antar_date = current_maha_date

            for j in range(9):
                antar_idx = (maha_idx + j) % 9
                antar_planet = self.dasha_lords[antar_idx]
                antar_years_val = (maha_years * self.dasha_years[antar_idx]) / 120.0
                antar_end_date = curr_antar_date + timedelta(
                    days=antar_years_val * 365.25
                )

                antardashas.append({
                    "planet": antar_planet,
                    "start": curr_antar_date.strftime("%Y-%m-%d"),
                    "end": antar_end_date.strftime("%Y-%m-%d"),
                })
                curr_antar_date = antar_end_date

            timeline.append({
                "maha_planet": maha_planet,
                "start": current_maha_date.strftime("%Y-%m-%d"),
                "end": maha_end_date.strftime("%Y-%m-%d"),
                "duration": f"{maha_years} سنة",
                "antardashas": antardashas,
            })
            current_maha_date = maha_end_date

        return timeline

    def get_ketu_past_life_profile(self, ketu_sign_str):
        if "الحمل" in ketu_sign_str:
            return {
                "title": "قائد عسكري ميداني، محارب قبلي، أو رائد هجرات بشرية كبرى عبر الحدود.",
                "wealth": "ثروات متقلبة وموسمية؛ مستمدة من الغنائم، الخراج العسكري، والممتلكات المنتزعة بالقوة.",
                "region": "السهوب الآسيوية، السفوح الجبلية لآسيا الوسطى، أو شمال أوروبا القديمة.",
                "death": "مفاجئ وعنيف في ساحة المعركة، متأثراً بإصابة مباشرة من سلاح حاد أو نزيف.",
                "akashic_lesson": "التحول من العدوان الفردي إلى الدبلوماسية وبناء السلام (درس رااهو في الميزان)."
            }
        elif "الثور" in ketu_sign_str:
            return {
                "title": "مالك أراضي إقطاعي، مرابي ملكي، أو تاجر مجوهرات وأحجار كريمة نادرة.",
                "wealth": "ثراء فاحش، مستقر وطويل الأمد؛ عقارات، أصول ملموسة، ومقتنيات ذهبية ضخمة.",
                "region": "وادي النيل، الهلال الخصيب، فارس القديمة، أو جزر المتوسط الغنية.",
                "death": "هادئ وبطيء في الشيخوخة نتيجة التخمة، السمنة المفرطة، أو أزمة قلبية مرتبطة بالرفاهية.",
                "akashic_lesson": "الالتزام بالتخلي عن التعلق المادي الخانق والانفتاح على التطور الروحي (درس رااهو في العقرب)."
            }
        else:
            return {
                "title": "متصوف، ناسخ كتب مقدسة، شاعر روحي زاهد، أو رحالة جوال.",
                "wealth": "زهيد ماديًا وغني روحيًا؛ عاش على الكفاف والهبات البسيطة متجردًا من كل ملذات الدنيا.",
                "region": "قمم الهيمالايا، أديرة أيرلندا النائية، أو السواحل الشرقية.",
                "death": "غرق في عرض البحر، اختفاء طوعي في البرية، أو مرض روحي غامض.",
                "akashic_lesson": "الاندماج الإيجابي في العالم المادي بدل الهروب التام إلى العزلة الروحية (درس رااهو في العذراء)."
            }

    def export_complete_html(self):
        matrix = self.calculate_matrix_of_destiny()
        vedic = self.calculate_vedic_nodes_and_moon()
        karmic_info = self.get_ketu_past_life_profile(vedic["ketu_sign"])
        name_vib = self.get_name_vibration()
        timeline = self.generate_detailed_timeline_with_antardasha()

        center_desc = self.ENERGY_MEANINGS.get(matrix["center"], "طاقة فريدة من الأركانا الكبرى.")
        name_vib_desc = self.ENERGY_MEANINGS.get(name_vib, "طاقة اسمية أكاشية فريدة.")
        p1_desc = self.ENERGY_MEANINGS.get(matrix["p1"], "طاقة الشخصية.")
        p2_desc = self.ENERGY_MEANINGS.get(matrix["p2"], "طاقة الروحانيات.")
        p3_desc = self.ENERGY_MEANINGS.get(matrix["p3"], "طاقة القدر.")
        p4_desc = self.ENERGY_MEANINGS.get(matrix["p4"], "طاقة الأرضية.")

        money_desc = self.ENERGY_MEANINGS.get(matrix["money_line"], "طاقة مالية وموارد.")
        love_desc = self.ENERGY_MEANINGS.get(matrix["love_line"], "طاقة علاقات وتناغم.")
        health_desc = self.ENERGY_MEANINGS.get(matrix["health_line"], "طاقة حيوية وصحة جسدية.")

        timeline_html = ""
        for t in timeline:
            antar_rows = ""
            for ant in t["antardashas"]:
                antar_rows += f"<tr><td>{ant['planet']}</td><td>{ant['start']}</td><td>{ant['end']}</td></tr>"

            timeline_html += f"""
            <div class="maha-box">
                <div class="maha-header">
                    <span>الفترة الكبرى (Mahadasha): <strong>{t['maha_planet']}</strong> ({t['duration']})</span>
                    <span>{t['start']} إلى {t['end']}</span>
                </div>
                <table>
                    <thead>
                        <tr>
                            <th>الفترة الفرعية (Antardasha)</th>
                            <th>تاريخ البداية</th>
                            <th>تاريخ النهاية</th>
                        </tr>
                    </thead>
                    <tbody>
                        {antar_rows}
                    </tbody>
                </table>
            </div>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>التقرير الشامل: الكارما وسجلات الأكاشا - {self.full_display_name}</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;800&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Cairo', sans-serif;
            background-color: #030712;
            color: #f3f4f6;
            margin: 0;
            padding: 20px;
        }}
        .container {{
            max-width: 950px;
            margin: auto;
            background: #0f172a;
            border-radius: 16px;
            box-shadow: 0 25px 50px rgba(0,0,0,0.8);
            padding: 40px;
            border: 1px solid #1e293b;
        }}
        h1 {{
            text-align: center;
            color: #f59e0b;
            font-size: 28px;
            margin-bottom: 5px;
        }}
        .subtitle {{
            text-align: center;
            color: #94a3b8;
            font-size: 14px;
            margin-bottom: 30px;
        }}
        .grid-box {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 25px;
        }}
        .meta-card {{
            background: #1e293b;
            border-radius: 8px;
            padding: 15px;
            border-right: 4px solid #f59e0b;
        }}
        .meta-card span {{
            color: #fbbf24;
            font-weight: bold;
        }}
        .section {{
            margin-bottom: 25px;
            padding: 18px 22px;
            background: #172033;
            border-radius: 10px;
            border-left: 4px solid #38bdf8;
        }}
        .section h3 {{
            margin: 0 0 8px 0;
            color: #38bdf8;
            font-size: 18px;
        }}
        .section p {{
            margin: 0;
            color: #cbd5e1;
            font-size: 16px;
            line-height: 1.6;
        }}
        .maha-box {{
            background: #1e293b;
            border-radius: 10px;
            margin-bottom: 20px;
            padding: 15px;
            border: 1px solid #334155;
        }}
        .maha-header {{
            display: flex;
            justify-content: space-between;
            background: #0284c7;
            color: white;
            padding: 12px 15px;
            border-radius: 6px;
            font-size: 15px;
            font-weight: bold;
            margin-bottom: 10px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: #0f172a;
            border-radius: 6px;
            overflow: hidden;
        }}
        th, td {{
            padding: 10px 12px;
            text-align: right;
            border-bottom: 1px solid #1e293b;
            font-size: 13px;
        }}
        th {{
            background: #334155;
            color: #e2e8f0;
            font-weight: 600;
        }}
        tr:last-child td {{
            border-bottom: none;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            font-size: 12px;
            color: #64748b;
            border-top: 1px solid #334155;
            padding-top: 15px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>تقرير الأكاشا ومصفوفة القدر المتقدم (مخصص لـ: {self.full_display_name})</h1>
        <div class="subtitle">تحليل زمني دقيق يربط مصفوفة القدر، التنجيم الهندي، وسجلات الأكاشا</div>
        
        <div class="grid-box">
            <div class="meta-card">اسم المستفيد: <span>{self.full_display_name}</span></div>
            <div class="meta-card">تاريخ الميلاد: <span>{self.birth_date.strftime('%Y-%m-%d')}</span></div>
            <div class="meta-card">طاقة المركز (الروح): <span>الأركانا #{matrix['center']}</span></div>
            <div class="meta-card">تردد الاسم الأكاشي: <span>الرقم {name_vib}</span></div>
            <div class="meta-card">زاوية الشخصية (P1): <span>الأركانا #{matrix['p1']}</span></div>
            <div class="meta-card">زاوية الروحانيات (P2): <span>الأركانا #{matrix['p2']}</span></div>
            <div class="meta-card">زاوية القدر (P3): <span>الأركانا #{matrix['p3']}</span></div>
            <div class="meta-card">الأرضية الرابعة (P4): <span>الأركانا #{matrix['p4']}</span></div>
            <div class="meta-card">موقع كيتو (الجذور الكارمية): <span>{vedic['ketu_sign']}</span></div>
            <div class="meta-card">موقع راهو (مسار التطور): <span>{vedic['rahu_sign']}</span></div>
        </div>

        <div class="section">
            <h3>🌟 التحليل العميق لطاقة المركز (طاقة الروح الأساسية)</h3>
            <p><strong>الأركانا #{matrix['center']}:</strong> {center_desc}</p>
        </div>

        <div class="section">
            <h3>🔤 التحليل العميق لتردد الاسم الأكاشي</h3>
            <p><strong>الرقم {name_vib}:</strong> {name_vib_desc}</p>
        </div>

        <div class="section">
            <h3>📐 معاني أركانات الزوايا الأساسية في مصفوفة القدر</h3>
            <p>👤 <strong>زاوية الشخصية (P1 - الأركانا #{matrix['p1']}):</strong> {p1_desc}</p>
            <p style="margin-top: 10px;">🕊️ <strong>زاوية الروحانيات (P2 - الأركانا #{matrix['p2']}):</strong> {p2_desc}</p>
            <p style="margin-top: 10px;">⏳ <strong>زاوية القدر (P3 - الأركانا #{matrix['p3']}):</strong> {p3_desc}</p>
            <p style="margin-top: 10px;">🏛️ <strong>الأرضية الرابعة (P4 - الأركانا #{matrix['p4']}):</strong> {p4_desc}</p>
        </div>

        <div class="section">
            <h3>📊 خطوط الطاقة في المصفوفة (المال، العلاقات، الصحة)</h3>
            <p>💰 <strong>خط المال (Money Line - الأركانا #{matrix['money_line']}):</strong> {money_desc}</p>
            <p style="margin-top: 10px;">❤️ <strong>خط العلاقات (Love Line - الأركانا #{matrix['love_line']}):</strong> {love_desc}</p>
            <p style="margin-top: 10px;">🛡️ <strong>خط الصحة (Health Line - الأركانا #{matrix['health_line']}):</strong> {health_desc}</p>
        </div>

        <div class="section">
            <h3>🏛️ المهنة والمنصب في الحياة السابقة</h3>
            <p>{karmic_info['title']}</p>
        </div>

        <div class="section">
            <h3>💰 مستوى الثراء والموارد المالية السابقة</h3>
            <p>{karmic_info['wealth']}</p>
        </div>

        <div class="section">
            <h3>🌍 الجغرافيا الثقافية والبلدان</h3>
            <p>{karmic_info['region']}</p>
        </div>

        <div class="section">
            <h3>⏳ طبيعة ونهاية الانتقال (الموت الكارمي)</h3>
            <p>{karmic_info['death']}</p>
        </div>

        <div class="section">
            <h3>✨ الدرس الأكاشي والكارمي الحالي</h3>
            <p>{karmic_info['akashic_lesson']}</p>
        </div>

        <div class="section">
            <h3>🌀 الجدول الزمني الكامل للفترات الكبرى والفرعية (Mahadasha & Antardasha)</h3>
            <p>يتيح لك هذا التسلسل الهرمي تتبع تأثير الكواكب بدقة فائقة على مدار سنين العمر:</p>
            {timeline_html}
        </div>

        <div class="footer">
            جميع الحقوق محفوظة - الفلكي استرو رادار
        </div>
    </div>
</body>
</html>
"""
        return html_content

    def export_jafr_esoteric_html(self):
        jafr = self.calculate_jafr_esoteric_profile()
        
        return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>التقرير الطاقي الباطني حسب علم الجفر - {self.full_display_name}</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;800&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Cairo', sans-serif; background-color: #050515; color: #f3f4f6; margin: 0; padding: 20px; }}
        .container {{ max-width: 950px; margin: auto; background: #0f172a; border-radius: 16px; box-shadow: 0 25px 50px rgba(0,0,0,0.8); padding: 40px; border: 1px solid #3b82f6; }}
        h1 {{ text-align: center; color: #38bdf8; font-size: 28px; margin-bottom: 5px; }}
        .subtitle {{ text-align: center; color: #94a3b8; font-size: 14px; margin-bottom: 30px; }}
        .grid-box {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 25px; }}
        .meta-card {{ background: #1e293b; border-radius: 8px; padding: 15px; border-right: 4px solid #38bdf8; }}
        .meta-card span {{ color: #38bdf8; font-weight: bold; }}
        .section {{ margin-bottom: 25px; padding: 18px 22px; background: #1e293b; border-radius: 10px; border-left: 4px solid #f59e0b; }}
        .section h3 {{ margin: 0 0 8px 0; color: #f59e0b; font-size: 18px; }}
        .section p {{ margin: 0; color: #cbd5e1; font-size: 16px; line-height: 1.6; }}
        .footer {{ text-align: center; margin-top: 40px; font-size: 12px; color: #64748b; border-top: 1px solid #334155; padding-top: 15px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔮 التقرير الطاقي الباطني حسب علم الجفر وحساب الجمل الكبير</h1>
        <div class="subtitle">المستفيد: {self.full_display_name} | المجموع الحرفي: {jafr['total_val']}</div>
        
        <div class="grid-box">
            <div class="meta-card">الاسم واسم الأم: <span>{self.full_display_name}</span></div>
            <div class="meta-card">البرج الباطني (الطالع): <span>{jafr['zodiac']}</span></div>
            <div class="meta-card">درجة البرج: <span>{jafr['degree']}</span></div>
            <div class="meta-card">المنزلة الرقمية (القمرية): <span>{jafr['lunar_mansion']}</span></div>
            <div class="meta-card">الطبع الغالب: <span>{jafr['element']}</span></div>
            <div class="meta-card">الطبع المفقود (للتوازن): <span>{jafr['missing_element']}</span></div>
        </div>

        <div class="section">
            <h3>🧠 التوازن الطاقي والنفسي</h3>
            <p>{jafr['psychology']}</p>
        </div>

        <div class="section">
            <h3>🩺 الاستعدادات للأمراض المستقبلية والصحية</h3>
            <p>{jafr['diseases']}</p>
        </div>

        <div class="section">
            <h3>🥗 الأغذية والأعشاب المناسبة لطبعك</h3>
            <p>{jafr['foods']}</p>
        </div>

        <div class="section">
            <h3>⚡ تأثير الطقس على الطاقة الجنسية والجسدية</h3>
            <p>{jafr['weather_effect']}</p>
        </div>

        <div class="section">
            <h3>📅 الأيام والتواريخ المحظوظة والمحسوسة</h3>
            <p>{' | '.join(jafr['lucky_days'])}</p>
        </div>

        <div class="section">
            <h3>💍 المعدن والأحجار الكريمة المناسبة</h3>
            <p>{jafr['metal_stone']}</p>
        </div>

        <div class="section">
            <h3>👤 نوع الطاقة الشخصية وطبيعة العلاقات الاجتماعية</h3>
            <p><strong>نوع الطاقة:</strong> {jafr['personality_type']}<br><br><strong>طبيعة العلاقات:</strong> {jafr['social_relations']}</p>
        </div>

        <div class="section">
            <h3>👶 عقدة النكاح والذرية والانجاب</h3>
            <p>{jafr['offspring']}</p>
        </div>

        <div class="section">
            <h3>💼 المجالات المهنية والتجارية الأنسب ونمط تدفق الأموال</h3>
            <p><strong>المجالات المهنية:</strong> {jafr['business_fields']}<br><br><strong>تدفق الأموال:</strong> {jafr['money_flow']}</p>
        </div>

        <div class="section">
            <h3>🧿 القابليات الطاقية (الحسد والعين) والكارما الموروثة</h3>
            <p><strong>العين والحسد:</strong> {jafr['evil_eye']}<br><br><strong>كارما الرحم:</strong> {jafr['karmic_inheritance']}</p>
        </div>

        <div class="section">
            <h3>📜 الأسماء والآيات والأسماء الحسنى للتحصين والعلاج</h3>
            <p>{jafr['spiritual_cure']}</p>
        </div>

        <div class="section">
            <h3>🌍 المدن والدول المناسبة للسكن أو السفر</h3>
            <p>{jafr['locations']}</p>
        </div>

        <div class="section">
            <h3>⏳ التوقعات الكبرى (الثروة، الشهرة، السجن، العمليات، وزواجك)</h3>
            <p>
                <strong>💰 الثروة ومرحلة العمر:</strong> {jafr['wealth_period']}<br><br>
                <strong>🌟 الشهرة:</strong> {jafr['fame']}<br><br>
                <strong>⚖️ خطر السجن:</strong> {jafr['prison']}<br><br>
                <strong>🏥 العمليات الجراحية الكبرى:</strong> {jafr['surgery']}<br><br>
                <strong>💍 وقت زواجك المتوقع:</strong> {jafr['marriage']}
            </p>
        </div>

        <div class="footer">تم إصدار هذا التقرير الباطني عبر محرك علم الحرف والجفر الفلكي - استرو رادار</div>
    </div>
</body>
</html>
"""


# --- واجهة Streamlit الرسومية ---
def karmic_tab():
    
    st.title("🌟 محرك التنجيم الهندي / الأكاشا و علم الجفر")
    st.markdown("### استخراج مصفوفة القدر والتقارير الطاقية الباطنية - استرو رادار")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("إعدادات الاسم الأول")
        first_name_type = st.selectbox("نوع الاسم الأول:", ["مفرد", "مركب"], key="f_type")
        if first_name_type == "مفرد":
            first_name_part1 = st.text_input("أدخل الاسم الأول المفرد:", value="فاطمة", key="fn1")
            first_name_part2 = ""
        else:
            first_name_part1 = st.text_input("الشطر الأول من الاسم الأول:", value="فاطمة", key="fn1_comp")
            first_name_part2 = st.text_input("الشطر الثاني من الاسم الأول:", value="الزهراء", key="fn2_comp")
            
    with col2:
        st.subheader("إعدادات اسم الأم و تاريخ الميلاد")
        mother_name_type = st.selectbox("نوع اسم الأم:", ["مفرد", "مركب"], key="m_type")
        if mother_name_type == "مفرد":
            mother_name_part1 = st.text_input("أدخل اسم الأم المفرد:", value="رجاء", key="mn1")
            mother_name_part2 = ""
        else:
            mother_name_part1 = st.text_input("الشطر الأول من اسم الأم:", value="", key="mn1_comp")
            mother_name_part2 = st.text_input("الشطر الثاني من اسم الأم:", value="", key="mn2_comp")
            
    birth_date_input = st.date_input("تاريخ الميلاد:", value=date(2005, 4, 17), min_value=date(1960, 1, 1))
        
    submitted = st.button("توليد التقرير الكارمي الشامل")
    jafr_submitted = st.button("🔮 التقرير الطاقي لك حسب علم الجفر")
        
    is_first_comp = (first_name_type == "مركب")
    is_mother_comp = (mother_name_type == "مركب")
    
    if submitted:
        if not first_name_part1.strip() or not mother_name_part1.strip():
            st.warning("يرجى إدخال الحقول المطلوبة بشكل صحيح.")
            return
            
        engine = MasterKarmicEngineWithAntardasha(
            first_name_part1, first_name_part2, mother_name_part1, mother_name_part2, 
            is_first_comp, is_mother_comp, birth_date_input.strftime("%Y-%m-%d")
        )
        html_report = engine.export_complete_html()
        
        st.success("تم توليد التقرير الكارمي الشامل بنجاح!")
        st.download_button(
            label="📥 تحميل التقرير الشامل بصيغة HTML",
            data=html_report,
            file_name=f"Karmic_Report_{first_name_part1}.html",
            mime="text/html"
        )
        show_html(html_report, 950)

    if jafr_submitted:
        if not first_name_part1.strip() or not mother_name_part1.strip():
            st.warning("يرجى إدخال الحقول المطلوبة بشكل صحيح.")
            return
            
        engine = MasterKarmicEngineWithAntardasha(
            first_name_part1, first_name_part2, mother_name_part1, mother_name_part2, 
            is_first_comp, is_mother_comp, birth_date_input.strftime("%Y-%m-%d")
        )
        jafr_report = engine.export_jafr_esoteric_html()
        
        st.success("تم توليد التقرير الطاقي حسب علم الجفر بنجاح!")
        st.download_button(
            label="📥 تحميل تقرير علم الجفر بصيغة HTML (قابل للطباعة)",
            data=jafr_report,
            file_name=f"Jafr_Report_{first_name_part1}.html",
            mime="text/html"
        )
        show_html(jafr_report, 950)

DB = {
    "⚔️ عنف": {
        "intro": "رؤية العنف في المنام كثيراً ما تعكس ضغطاً داخلياً أو خصومة مكتومة، وقد تكون تنبيهاً من أذى كلامي أو معاملة جافة.",
        "psy": "غالباً تعبّر عن غضب مكبوت أو إحباط لم تجد له مخرجاً في اليقظة.",
        "items": {
            "الضرب": ("الضرب بغير ألم قد يدل على نفع يصلك من الضارب أو توجيه ونصيحة.", "الضرب المؤلم يدل على كلام جارح أو خصومة، وقد يدل على خسارة معنوية.", {}),
            "الطعن بسكين": ("قد يدل على كلام مؤثر أو قرار حاسم تتخذه وتنتفع به.", "قد يدل على غدر بالكلام أو خيانة من قريب، فاحذر من أسرار تبوح بها.", {}),
            "إطلاق النار": ("قد يدل على سرعة في إنجاز أمر أو خبر يصل فجأة.", "قد يدل على كلام عنيف أو خبر مزعج، أو ضغط من جهة ما.", {}),
            "القتل": ("قتل من تعرفه قد يدل على قطع صلة أو انتهاء حال والانتقال لغيره، وليس موتاً حقيقياً.", "قد يدل على وزر أو ظلم لشخص، أو خوف داخلي من عاقبة تصرف ما.", {}),
            "الدم": ("قد يدل على مال أو رزق إن كان من غير أذى.", "قد يدل على حرام أو معصية أو مرض إن كان كثيراً ومؤلماً.", {}),
            "الهروب من مهاجم": ("النجاة والهروب يدلان على الخلاص من همّ أو عدو.", "قد يدل على خوف من مواجهة أمر مؤجل، أو شعور بالضعف أمام ضغط.", {}),
            "الاختناق/الكتم": ("نادراً ما يكون محموداً، وقد يدل على التحرر بعد ضيق إن تبعه انفراج.", "يدل على ضيق في الصدر وهمّ مقيم، أو دَين أو التزام ثقيل.", {}),
            "مشاهدة جريمة": ("قد يدل على كشف أمر خفي كان يُدبَّر حولك.", "قد يدل على قلق من فتنة أو خبر سوء يخص من حولك.", {}),
        },
    },
    "💍 زواج": {
        "intro": "الزواج في الرؤيا يدل عموماً على ارتباط بأمر جديد: شراكة أو عمل أو حال مستجد، وقد يدل على الزواج الفعلي لمن هو في سنّه.",
        "psy": "تعبّر عن رغبة في الاستقرار والانتماء أو حاجة عاطفية.",
        "items": {
            "الزواج من شخص معروف": ("قد يدل على خير ونفع يأتيك من ذلك الشخص أو من صلة تجمعكما.", "قد يدل على التزام يثقلك أو خلاف قادم معه.", {"أنثى": "قد تدل للعزباء على قرب نصيب أو خطبة، وللمتزوجة على تجدد المودة.", "ذكر": "قد تدل على شراكة أو منفعة من جهة الشخص المذكور."}),
            "الزواج من شخص مجهول": ("يدل على باب رزق أو حال جديد لا تعرف تفاصيله بعد.", "قد يدل على قلق من المجهول أو تسرع في قرار.", {}),
            "حفل عرس": ("الفرح الهادئ بلا غناء صاخب يدل على بشارة وخير.", "الضجيج الشديد أو الحزن في العرس قد يدل على همّ أو خبر مكدّر.", {}),
            "فستان زفاف / بدلة عرس": ("يدل على سترة وزينة وبشارة.", "تمزقه أو ضيقه قد يدل على تعثر أمر أو تأخر نصيب.", {}),
            "الخطبة": ("يدل على وعد بخير أو بداية مشروع قريب.", "قد يدل على تردد أو وعد لا يتم.", {}),
            "الطلاق": ("قد يدل على الانفكاك من التزام وراحة بعده.", "قد يدل على مخاوف في العلاقة أو جفاء، فيُنصح بحسن الحوار.", {}),
            "حضور زواج قريب": ("يدل على فرح يصيب الأسرة أو اجتماع شمل.", "قد يدل على مسؤولية أو التزام مالي تجاه القريب.", {}),
        },
    },
    "✈️ سفر": {
        "intro": "السفر في المنام يدل على انتقال من حال إلى حال، وتتحدد دلالته بوسيلة السفر ووضوح الطريق وسلامة الوصول.",
        "psy": "تعبّر عن رغبة في التغيير أو الهروب من روتين ضاغط.",
        "items": {
            "ركوب طائرة": ("يدل على علوّ همّة وبلوغ مقصد بسرعة.", "الاضطراب أو السقوط قد يدل على قلق من مشروع كبير أو تسرع فيه.", {}),
            "ركوب سيارة": ("يدل على تيسير الأمور بقدر ما كانت القيادة سلسة.", "تعطلها أو انحرافها قد يدل على عوائق مؤقتة.", {}),
            "السفر بحراً": ("يدل على رزق واسع وتجربة جديدة مع سلامة إن كان البحر هادئاً.", "اضطراب البحر قد يدل على فتنة أو شدة تمرّ بها ثم تزول بإذن الله.", {}),
            "ضياع الطريق": ("قد يدل على مرحلة مراجعة تنتهي باهتداء.", "يدل على حيرة وتردد في قرار مهم.", {}),
            "ضياع الحقيبة / جواز السفر": ("قد يدل على التخفف من عبء.", "يدل على فوات فرصة أو انشغال بالبال بأمر ضائع.", {}),
            "الوصول إلى مدينة جميلة": ("يدل على بشارة وانفراج وحسن عاقبة.", "قد يدل على أمنية يصعب تحقيقها الآن.", {}),
            "فوات القطار / الرحلة": ("قد يدل على تأخير فيه خير خفي.", "يدل على قلق من تفويت فرصة أو التزام.", {}),
        },
    },
    "👻 رعب وعالم سفلي": {
        "intro": "الرؤى المخيفة تُصنَّف عند العلماء غالباً في «الحُلم» وهو ما يكرهه الإنسان، وقد يكون من تهويل الشيطان أو من أثر خوف وقلق في النفس.",
        "psy": "غالباً تعبّر عن توتر أو خوف مكبوت أو إرهاق ذهني.",
        "items": {
            "رؤية جنّي أو شيطان": ("الغلبة عليه أو طرده يدل على قوة الإيمان والنجاة من كيد عدو.", "الخوف منه قد يدل على وسوسة أو قلق، ويُستحب التحصن بالأذكار.", {}),
            "مطاردة شخص مخيف": ("النجاة منه تدل على الخلاص من همّ.", "قد تدل على ضغط أو مسؤولية تتهرب منها.", {}),
            "ثعبان / أفعى": ("قتلها يدل على الانتصار على عدو، وقد تدل على مال أو سلطان.", "لدغتها قد تدل على عدو يتربص أو غدر من قريب.", {}),
            "بيت مهجور": ("قد يدل على ماضٍ تعود لمراجعته بخير.", "قد يدل على وحدة أو فراغ روحي أو حاجة لإصلاح أمر مهمل.", {}),
            "المقبرة": ("قد تدل على عبرة وتذكير بالآخرة وصلة بالمتوفين بالدعاء.", "قد تدل على حزن مقيم أو قطع رحم يحتاج إصلاحاً.", {}),
            "الظلام والسراديب": ("الخروج من الظلام إلى نور يدل على هداية وفرج.", "البقاء فيه يدل على حيرة وهمّ وضيق.", {}),
            "السقوط في هاوية": ("قد يدل على زوال حمل ثقيل.", "غالباً يدل على قلق من فقدان مكانة أو مال.", {}),
            "الجاثوم (ثقل على الصدر)": ("ينتهي غالباً بالتخلص منه مع الاستعاذة وتغيير جنبة النوم.", "كثيراً ما يرتبط بالإرهاق وقلة النوم، ويُوصى بالرقية الشرعية والراحة.", {}),
        },
    },
    "💰 مال": {
        "intro": "المال في المنام يدل على الرزق والعلم والمنزلة، وتختلف دلالته باختلاف نوعه وكيف نلته.",
        "psy": "تعبّر عن حاجة للأمان المادي أو انشغال بالنفقات.",
        "items": {
            "العثور على مال": ("يدل على رزق قادم من غير تعب أو فرصة مفاجئة.", "قد يدل على هم بسبب المال أو أمانة عندك.", {}),
            "فقدان المال": ("قد يدل على إنفاق في خير أو تخفف من مسؤولية.", "قد يدل على خسارة أو انشغال بها.", {}),
            "الذهب": ("يدل على زينة وقيمة ومنزلة أو علم.", "قد يدل على همّ أو تعب بسبب الزينة والتباهي.", {"ذكر": "الذهب للرجل قد يُكره في بعض التأويل ما لم يكن خاتماً أو زينة معتبرة.", "أنثى": "الذهب للمرأة يدل على زينة وخير غالباً."}),
            "النقود الورقية": ("تدل على رزق قريب ولكنه محدود.", "قد تدل على التزامات وديون قصيرة الأجل.", {}),
            "السرقة": ("استرداد المسروق يدل على عودة حق.", "السرقة منك تدل على ضياع فرصة أو كلام فيك، فاحذر الغيبة.", {}),
            "الدَّين": ("سداد الدين يدل على انفراج وطمأنينة.", "تراكمه يدل على ضغط مالي أو التزام معنوي.", {}),
            "الكنز": ("يدل على علم نافع أو رزق عظيم بعد جهد.", "قد يدل على طمع أو فتنة بالمال.", {}),
        },
    },
    "🥊 شجار": {
        "intro": "الشجار في الرؤيا يعكس تنافساً أو خلافاً مكتوماً، وعاقبته في المنام تدل على عاقبة الأمر.",
        "psy": "غالباً يعبّر عن توتر في علاقة أو شعور بالظلم.",
        "items": {
            "الخصام مع صديق": ("يدل على مصارحة تنتهي بتجدد الصحبة.", "قد يدل على فتور أو سوء فهم يحتاج لعتاب هادئ.", {}),
            "مشاجرة مع غريب": ("الغلبة تدل على تخطي عائق أو منافس.", "قد تدل على خصومة من جهة لا تتوقعها.", {}),
            "الصراخ": ("قد يدل على تفريغ ضيق وبعده راحة.", "قد يدل على كبت وعجز عن التعبير.", {}),
            "الانتصار في الشجار": ("يدل على ظفر بحق أو غلبة بالحجة.", "إن صاحبه شعور بالندم فقد يدل على تسرع قولك أو فعلك.", {}),
            "الهزيمة في الشجار": ("قد يدل على تواضع ينتهي بخير.", "يدل على ضغط أو خوف من خصم أو موقف.", {}),
            "الصلح بعد الخصام": ("يدل على خير وبركة وإصلاح ذات البين.", "قد يدل على تنازل لا ترضاه تماماً.", {}),
        },
    },
    "💼 وظيفة": {
        "intro": "الوظيفة في الرؤيا ترمز إلى السعي والرزق والمسؤولية، وتدل أحوالها على أحوال المعيشة.",
        "psy": "غالباً تعبّر عن قلق الإنجاز أو الخوف من التقييم.",
        "items": {
            "ترقية أو منصب": ("بشارة بتوفيق وزيادة خير ومسؤولية.", "قد تدل على عبء جديد يثقلك.", {}),
            "الفصل من العمل": ("قد يدل على التخلص من بيئة مرهقة وفرصة أفضل.", "يدل على قلق من الاستقرار الوظيفي.", {}),
            "مقابلة عمل": ("يدل على فرصة قريبة وقبول.", "قد يدل على توتر من تقييم الناس لك.", {}),
            "خلاف مع المدير": ("قد يدل على تصحيح مسار وحصول تقدير.", "يدل على ضغط في العمل أو قلق من تسلط.", {}),
            "التأخر عن العمل": ("تنبيه لتنظيم الوقت دون ضرر كبير.", "يدل على خوف من التقصير أو فوات أمر.", {}),
            "عمل في مكان جديد": ("يدل على تغيير حميد وانتقال نحو الأفضل.", "قد يدل على قلق من تغيير غير مرغوب.", {}),
            "الامتحان": ("النجاح يدل على قضاء حاجة وتوفيق.", "الرسوب أو ضياع الورقة يدل على خوف من محاسبة أو تقصير.", {}),
        },
    },
    "🏥 صحة ومشافي": {
        "intro": "المرض والمستشفى في الرؤيا لا يدلان بالضرورة على مرض حقيقي، فقد يدلان على ضعف دين أو همّ أو حاجة لعلاج أمر معنوي.",
        "psy": "غالباً تعكس قلقاً صحياً أو إرهاقاً جسدياً ونفسياً.",
        "items": {
            "دخول مستشفى": ("قد يدل على إصلاح حال وعلاج لهمّ قديم.", "قد يدل على هم صحي أو نفسي وحاجة لراحة.", {}),
            "الطبيب": ("يدل على نصيحة نافعة أو عالم يرشدك.", "قد يدل على قلق من تشخيص أو خبر.", {}),
            "المرض": ("قد يدل على تكفير ذنوب أو ضعف مؤقت يعقبه عافية.", "قد يدل على ضعف في الدين أو همّ، ويُنصح بالفحص الدوري وحسن العناية.", {}),
            "الشفاء": ("بشارة بزوال همّ وعافية.", "إن صاحبه قلق فقد يدل على رغبة في التعافي من ضائقة.", {}),
            "سقوط الأسنان": ("قد يدل على طول عمر أو توزيع مال في الأهل.", "قد يدل على خسارة قريب أو قلق عليهم، والأرجح أنه رمز للأهل والأقارب.", {}),
            "سقوط الشعر": ("قد يدل على قضاء دين أو تخفف من هم.", "قد يدل على ضيق مالي أو قلق من مظهر.", {}),
            "عملية جراحية": ("تدل على إزالة همّ أو التخلص من علاقة سامة.", "تدل على خوف من تغيير حاسم أو قلق صحي.", {}),
        },
    },
    "👨‍👩‍👧 أقارب": {
        "intro": "الأقارب في الرؤيا تدل على صلة الرحم وأحوالها، وأحوالهم في المنام قد تدل على أحوالك معهم.",
        "psy": "تعبّر عن مشاعر لم تُحسم تجاه العائلة.",
        "items": {
            "زيارة الأقارب": ("تدل على بركة وصلة رحم وخبر طيب.", "قد تدل على التزام اجتماعي يثقلك.", {}),
            "خصام مع قريب": ("قد يدل على صفاء بعد مصارحة.", "يدل على جفاء قائم يحتاج لصلح.", {}),
            "رؤية موت قريب حي": ("غالباً يدل على طول عمره أو تغير في حاله، وليس موتاً حقيقياً.", "قد يدل على قلق عليه أو فتور في العلاقة.", {}),
            "ولادة في العائلة": ("بشارة بخير وفرح قريب.", "قد تدل على مسؤولية جديدة.", {}),
            "اجتماع عائلي": ("يدل على بركة ومودة.", "قد يدل على حنين أو وحدة.", {}),
            "قريب متوفى يتحدث إليك": ("كلامه الطيب بشارة، وقد يكون تنبيهاً لدعاء أو صدقة عنه.", "قد يدل على حنين وحزن، فأكثِر له من الدعاء والصدقة.", {}),
            "حضور جنازة": ("قد تدل على عبرة وتوبة أو انتهاء هم.", "قد تدل على حزن أو قلق من فراق.", {}),
        },
    },
    "🏠 أهل (الوالدان والإخوة)": {
        "intro": "الوالدان رمز للأصل والبركة والسند، وأحوالهما في الرؤيا تدل على الرضا والبر وأحوال الرزق.",
        "psy": "تعبّر عن حاجة للأمان العاطفي أو شعور بالتقصير.",
        "items": {
            "رؤية الأب": ("تدل على سند وبركة ورضا.", "قد تدل على خوف من محاسبة أو ضغط من مسؤولية.", {}),
            "رؤية الأم": ("تدل على رحمة وعطاء ورزق.", "قد تدل على شوق أو قلق عليها.", {}),
            "غضب أحد الوالدين": ("قد يكون تنبيهاً لإصلاح أمر قبل أن يتفاقم.", "قد يدل على تقصير في البر أو توتر في العلاقة.", {}),
            "الوالد المتوفى يعطيك شيئاً": ("العطاء يدل على رزق وبركة ودعاء مستجاب.", "قد يدل على حنين ويستحب الدعاء له.", {}),
            "الإخوة": ("يدلون على قوة وسند.", "قد يدلون على منافسة أو خلاف.", {}),
            "بيت العائلة": ("يدل على استقرار وسكينة.", "قد يدل على شوق للماضي أو خلافات قديمة.", {}),
        },
    },
    "💑 زوج أو شريك": {
        "intro": "الشريك في الرؤيا يرمز للسكن والمودة، وأحواله في المنام ترتبط بأحوال العلاقة.",
        "psy": "تعبّر عن مشاعر العلاقة، من الطمأنينة إلى الشك.",
        "items": {
            "رؤية الشريك مبتسماً": ("تدل على مودة وصفاء ورزق.", "قد تدل على أن الابتسامة تخفي أمراً غير مُصرَّح به.", {}),
            "خيانة الشريك": ("رؤيا الخيانة كثيراً ما تكون من حديث النفس ولا تدل على وقوع فعلي، وقد تدل على حرص ومحبة.", "تدل على قلق وشك أو انشغال عاطفي، فالأولى المصارحة لا الاتهام.", {}),
            "شجار مع الشريك": ("يدل على تفريغ ضيق ويعقبه تفاهم.", "قد يدل على توتر مكتوم يحتاج لحوار.", {}),
            "الفراق": ("قد يدل على تغيير في طبيعة العلاقة نحو الأفضل.", "يدل على خوف من الفقد أو بعد عاطفي.", {}),
            "الحمل": ("بشارة برزق وفرح وتجدد.", "قد يدل على مسؤولية وهمّ.", {"أنثى": "قد تدل على حمل فعلي أو بشارة بخير للعلاقة.", "ذكر": "تدل على رزق أو مشروع جديد."}),
            "هدية من الشريك": ("تدل على ود وخير.", "قد تدل على تعويض عن تقصير.", {}),
            "الغيرة": ("قد تدل على محبة وحرص.", "تدل على قلق وانعدام ثقة.", {}),
        },
    },
    "🧒 أولاد": {
        "intro": "الأولاد في الرؤيا من زينة الدنيا، وأحوالهم تدل على الرزق والهمّ ومدى استقرار البيت.",
        "psy": "تعبّر عن قلق الوالدين أو شعور بالمسؤولية.",
        "items": {
            "ولادة طفل": ("بشارة بخير وفرج، وهو في الغالب رمز لمشروع جديد.", "قد تدل على مسؤولية جديدة وقلق منها.", {}),
            "الحمل": ("يدل على خير ينمو ورزق قادم.", "قد يدل على همّ يحمله الإنسان.", {"أنثى": "قد تكون حمل فعلي أو بشارة.", "ذكر": "تدل على مشروع قادم أو التزام."}),
            "فقد طفل": ("إن وُجد فتدل على انكشاف همّ.", "تدل على قلق شديد عليه، فاحرص على الدعاء له.", {}),
            "مرض الطفل": ("قد يدل على تكفير وعافية قريبة.", "يدل على هم وقلق لا يكون بالضرورة واقعاً.", {}),
            "طفل يضحك": ("بشارة فرح ورزق.", "قد تدل على شوق إلى الطفولة.", {}),
            "نجاح الابن": ("يدل على بركة وقرة عين.", "قد يدل على قلق من مستقبله.", {}),
        },
    },
    "🌌 ما ورائيات": {
        "intro": "الرؤى الكونية والدينية تُعدّ من أعظم الرؤى، وتحتاج إلى تحرٍّ شديد وعدم الجزم، ويُستحسن عرضها على عالم ثقة.",
        "psy": "قد تعبّر عن بحث روحي أو قلق وجودي.",
        "items": {
            "الحرب": ("قد تدل على جهاد النفس وانتصار على عدو.", "قد تدل على فتنة أو اضطراب أو صراع داخلي.", {}),
            "نهاية العالم / القيامة": ("قد تدل على توبة ويقظة قلب وتذكير بالآخرة.", "قد تدل على خوف شديد أو تحول جذري في الحياة.", {}),
            "الجنة": ("بشارة وحسن عاقبة ورضا، وهي مبشِّرة في الغالب.", "قد تدل على اشتياق للطمأنينة.", {}),
            "النار": ("قد تدل على تحذير لتصحيح المسار ومراجعة النفس.", "تدل على خوف من تقصير أو ذنب يحتاج لتوبة.", {}),
            "الصلاة / المسجد": ("بشارة ثبات وهداية.", "قد تدل على تقصير يُنبَّه إليه.", {}),
            "رؤية ملائكة": ("بشارة وبركة وحفظ.", "قد تدل على مسؤولية أو تنبيه.", {}),
            "الكعبة / الحج": ("بشارة بخير وتوفيق وصلاح حال.", "قد تدل على شوق أو هم يتعلق بنية.", {}),
            "الميزان والحساب": ("تدل على عدل وحسن عاقبة.", "تدل على محاسبة النفس وخوف من التقصير.", {}),
            "دار عبادة لدين آخر": ("قد تدل على تأمل أو انفتاح فكري.", "قد تدل على حيرة أو تشتت عقدي يُعالج بالعلم والتأمل.", {}),
        },
    },
}



# ═══════════════════════════════════════════════════════════════
# عناصر إضافية للمجالات الموجودة (تُدمج مع القاموس أعلاه)
# الصيغة: "الرمز": (عند الارتياح، عند الانزعاج، {ملاحظة حسب الجنس})
# ═══════════════════════════════════════════════════════════════
EXTRA = {}

EXTRA["عنف"] = {
    "التهديد بسلاح": ("قد يدل على كلام شديد يعقبه نفع أو تنبيه لأمر تتهاون فيه.", "يدل على خوف من ضغط أو مطالبة، أو كلام يهددك من جهة ما.", {}),
    "السجن / الأسر": ("الخروج منه بشارة بفكاك همّ وانفراج كرب.", "البقاء فيه يدل على ضيق وقيد من دَين أو التزام أو علاقة.", {}),
    "التعذيب": ("قد يدل على تكفير ذنوب وابتلاء يعقبه أجر وراحة.", "يدل على شدة نفسية أو ضغط مستمر وشعور بالظلم.", {}),
    "رؤية جثة": ("قد تدل على انقضاء عداوة أو زوال همّ قديم.", "قد تدل على حزن أو خبر مكدّر أو إحباط في أمل.", {}),
    "الانتقام": ("قد يدل على نيل الحق بالطرق المشروعة.", "يدل على غل مكتوم، والأولى العفو أو أخذ الحق بالحكمة.", {}),
    "الاعتداء من قريب": ("قد يدل على نصح قاسٍ ينفعك.", "قد يدل على جفاء أو غدر في القول من القريب.", {}),
    "ضرب شخص آخر": ("إن كان للتأديب والإصلاح فيدل على نفع تقدّمه له.", "قد يدل على كلام جارح تقوله أو ظلم لأحد.", {}),
    "الحرق بالنار": ("قد يدل على تمحيص وتطهير من الذنوب.", "يدل على غضب شديد أو فتنة تصيبك أو همّ يحرق صبرك.", {}),
}

EXTRA["زواج"] = {
    "العودة للزوج السابق": ("قد تدل على صلح وجبر خاطر أو إحياء أمر كان قد انتهى.", "قد تدل على تعلق بالماضي أو خوف من الوحدة أو خلاف لم يُحسم.", {"أنثى": "للمطلقة قد تدل على حنين أو فرصة صلح إن كانت الظروف مواتية."}),
    "العودة للخطيب السابق": ("قد تدل على فرصة تجدد النصيب أو عودة أمر تأخر.", "قد تدل على ترددك أو بقاء أثر في القلب لم يلتئم.", {}),
    "زواج الميت": ("زواج المتوفى قد يدل على دعاء وصدقة تصله أو ختم أمر.", "قد يدل على حزن وحنين وحاجة لصلة بالدعاء.", {}),
    "تعدد الزوجات": ("قد يدل على سعة رزق أو توسّع في المسؤوليات.", "قد يدل على أعباء متضاعفة أو غيرة وتوتر.", {}),
    "زواج المحارم": ("هو من الرؤى الغريبة، ويُحمل غالباً على صلة رحم أو انتفاع من القريب.", "يدل غالباً على وسوسة أو حديث نفس، ويُستعاذ بالله منه.", {}),
    "الزواج من مشهور": ("قد يدل على علو همّة وتطلع إلى مكانة.", "قد يدل على أوهام أو تعلق بمثال بعيد المنال.", {}),
    "الهروب من الزواج": ("قد يدل على حرص على اختيار الأصلح قبل الإقدام.", "يدل على تخوف من الالتزام أو ضغط من الأهل.", {}),
    "المهر والذهب": ("يدل على كرامة ومنزلة وعطاء.", "قد يدل على التزامات مالية ثقيلة.", {}),
    "إلغاء العرس": ("قد يدل على صرف شر عنك وإن كان ظاهره الحزن.", "قد يدل على تأخر نصيب أو عوائق مؤقتة.", {}),
}

EXTRA["سفر"] = {
    "الهجرة إلى بلد آخر": ("تدل على تغيير حال إلى الأفضل وسعة رزق.", "قد تدل على قلق من الغربة أو من قرار مصيري.", {}),
    "العودة إلى الوطن": ("تدل على اجتماع شمل وانفراج وراحة بعد تعب.", "قد تدل على حنين أو شعور بعدم الاستقرار.", {}),
    "ركوب قطار": ("يدل على مسار منتظم وأمور تتحقق بترتيب.", "قد يدل على قلق من فوات الوقت أو قيود في الطريق.", {}),
    "الحج أو العمرة": ("من أحسن الرؤى: توفيق وصلاح وبشارة بخير.", "قد تدل على شوق أو نية مؤجلة تحتاج عزماً.", {}),
    "الغربة والوحدة": ("قد تدل على نضج واعتماد على النفس.", "تدل على شعور بالانعزال أو افتقاد للسند.", {}),
    "حادث في الطريق": ("النجاة منه تدل على صرف شر وحفظ.", "قد يدل على عجلة وتسرع، فيُنصح بالتأني في القرار.", {}),
    "عبور الجسر": ("يدل على انتقال من حال إلى حال بسلام.", "الخوف أثناءه قد يدل على قلق من مرحلة انتقالية.", {}),
    "عبور الحدود": ("يدل على تجاوز عقبة وتغيير بيئة.", "قد يدل على خوف من المجهول أو تعقيدات إدارية.", {}),
}

EXTRA["رعب"] = {
    "الاستغاثة وعدم القدرة على الصراخ": ("غالباً تنتهي بالاستيقاظ براحة، وتدل على ضغوط عابرة.", "ترتبط بالإرهاق والخوف، ويُستحب التحصين وتنظيم النوم.", {}),
    "رؤية ميت يخيف": ("قد يكون تذكيراً بالدعاء والصدقة له.", "قد يدل على قلق أو تأنيب ضمير أو حنين مشوب بخوف.", {}),
    "السحر والمشعوذ": ("قد يدل على كشف كيد أو نجاة منه.", "قد يدل على وسوسة وخوف من حسد، ويُحصَّن بالأذكار.", {}),
    "حشرات وعقارب": ("قتلها يدل على الغلبة على أعداء ضعفاء.", "لدغتها تدل على أذى كلامي أو عدو خفي.", {}),
    "ظل أسود يقف قربك": ("قد يكون من حديث النفس، ويزول بالذكر والطمأنينة.", "قد يدل على قلق أو وسوسة ويُنصح بالأذكار والاسترخاء قبل النوم.", {}),
    "الاحتجاز في مكان مظلم": ("الخروج منه بشارة بفرج وانكشاف همّ.", "يدل على ضيق نفسي وشعور بالحصار.", {}),
    "الأصوات الغريبة": ("قد تكون إشارة لتنبيه أو بشرى تُسمع.", "قد تدل على قلق أو إرهاق ذهني.", {}),
}

EXTRA["مال"] = {
    "الميراث": ("يدل على رزق قادم أو علم أو صلة طيبة بالأهل.", "قد يدل على خلاف حول الحقوق أو التزام ثقيل.", {}),
    "الراتب والمكافأة": ("يدل على رزق حلال ويسر في الأمور.", "قد يدل على قلق من التأخر أو النقص.", {}),
    "الشراء والبيع": ("البيع الرابح يدل على صفقة ناجحة وبركة.", "الغبن أو الخسارة تدل على تسرع في قرار مالي.", {}),
    "القرض والتمويل": ("يدل على عون وتيسير.", "يدل على همّ وضغط التزامات.", {}),
    "الفضة والجواهر": ("تدل على منزلة وجمال وعلم.", "قد تدل على همّ بسبب ترف وتباهٍ.", {}),
    "الإفلاس": ("قد يدل على التخلص من عبء مالي وبدء جديد.", "يدل على قلق شديد من فقر أو خسارة.", {}),
    "الصدقة": ("بشارة ببركة وحفظ وسعة رزق.", "قد تدل على تذكير بحق في مالك.", {}),
    "الاستثمار": ("يدل على نمو وفرصة تحتاج للحذر.", "يدل على مخاطرة وقلق من الخسارة.", {}),
}

EXTRA["شجار"] = {
    "خصام مع الجار": ("قد يدل على مصالحة وبركة في الجوار.", "قد يدل على إزعاج أو حسد أو سوء تفاهم.", {}),
    "شجار مع زميل عمل": ("قد يدل على تنافس شريف ينتهي بنفعك.", "قد يدل على كيد أو ضغط في العمل.", {}),
    "شجار بين الأقارب": ("قد يدل على كشف خلاف ثم إصلاح.", "قد يدل على قطيعة تحتاج إلى وساطة وصلة رحم.", {}),
    "الصلح مع الخصم": ("بشارة بصفاء قلب وراحة.", "قد يدل على مداراة لا ترضيك تماماً.", {}),
    "الشتم والسباب": ("قد يدل على كلام يقال في حقك ولا يضرك.", "تحذير من الغيبة والكلام السيئ، وقد يدل على ضيق مكبوت.", {}),
    "الاعتذار": ("يدل على تواضع وقبول وحسن عاقبة.", "قد يدل على شعور بالذنب تجاه أمر ما.", {}),
}


EXTRA["وظيفة"] = {
    "الرجوع إلى وظيفة سابقة": ("يدل على عودة رزق أو علاقة مهنية أو فرصة قديمة تتجدد.", "قد يدل على حنين للماضي أو عدم رضا عن الحال الحالي أو قلق من المستقبل المهني.", {}),
    "الرجوع إلى الدراسة": ("يدل على تجدد علم وفتح باب جديد.", "قد يدل على شعور بالنقص أو الحاجة لتطوير النفس.", {}),
    "الاستقالة": ("قد تدل على التحرر من عبء وبداية أفضل.", "قد تدل على ضغط وعدم رضا، أو خوف من قرار مصيري.", {}),
    "الراتب والعلاوة": ("يدل على بركة رزق وتقدير.", "قد يدل على قلق من نقص الدخل أو تأخره.", {}),
    "الاجتماع مع الإدارة": ("يدل على قبول ونجاح خطة أو طرح.", "قد يدل على خوف من المحاسبة والتقييم.", {}),
    "فتح مشروع تجاري": ("يدل على بداية خير وسعي مبارك إن كان المكان نظيفاً واسعاً.", "قد يدل على مخاطرة وقلق من الفشل.", {}),
    "زميل يخونك": ("قد يدل على كشف أمر كان خفياً.", "قد يدل على قلق من منافسة أو كيد خفي.", {}),
    "العمل الشاق": ("يدل على جهد يثمر بإذن الله.", "يدل على إرهاق وضغط مهني.", {}),
    "البطالة والبحث عن عمل": ("يدل على سعي سيثمر وتيسير قريب.", "يدل على قلق على الرزق والمستقبل.", {}),
}

EXTRA["صحة"] = {
    "زيارة مريض": ("تدل على أجر وبرّ وبركة.", "قد تدل على قلق على ذلك المريض أو التزام تجاهه.", {}),
    "الدواء والإبرة": ("يدل على علاج هم وبداية انفراج.", "قد يدل على خوف من علاج أو مواجهة مشكلة.", {}),
    "الحمية والرجيم": ("قد تدل على ضبط النفس وتنظيم الحياة.", "قد تدل على ضغط الجسد أو قلق على المظهر.", {}),
    "الإغماء": ("قد يدل على استراحة بعد تعب.", "يدل على إرهاق وحاجة إلى عناية بالصحة.", {}),
    "الدم عند الفحص": ("قد يدل على كشف أمر مخفي بخير.", "قد يدل على خوف من نتيجة أو خبر.", {}),
    "العمى أو فقد البصر": ("قد يدل على ترك نظر محرّم أو التوبة.", "قد يدل على حيرة وعدم وضوح رؤية في أمر ما.", {}),
    "الأسنان": ("سلامتها تدل على قوة الأهل والأقارب وطول العمر.", "تألمها أو تكسرها يدل على همّ يمس الأهل أو الأقارب.", {}),
    "الحجامة": ("تدل على تنقية الذنوب والهموم وراحة.", "قد تدل على همّ يزول بعد ألم.", {}),
    "الولادة": ("يسر وبشارة وفتح باب جديد.", "قد تدل على خوف من التزام جديد.", {"أنثى": "قد تدل للحامل على قرب موعدها بسلام، ولغيرها على فتح باب رزق."}),
}

EXTRA["أقارب"] = {
    "العودة للأهل بعد غياب": ("تدل على اجتماع الشمل وبركة وراحة.", "قد تدل على شوق أو إحساس بالغربة.", {}),
    "القطيعة مع قريب": ("قد تدل على قرب صلح وعودة وصال.", "تنبيه لصلة الرحم وإصلاح ما فسد.", {}),
    "خالة / عمة / عم / خال": ("هم من أصل البركة، وتدل رؤيتهم على سند وخير.", "قد تدل على اعتماد أو تدخل أو التزام عائلي.", {}),
    "الجد والجدة": ("يدلان على بركة وأصالة ودعاء مستجاب.", "قد يدلان على شوق وحنين أو تحذير حكيم.", {}),
    "زواج قريب بغير رضاك": ("قد يدل على إيثار وتحمل.", "قد يدل على ضغط عائلي أو قلق.", {}),
    "عيد أو وليمة عائلية": ("تدل على فرح وبركة وسعة رزق.", "قد تدل على التزام اجتماعي ثقيل.", {}),
    "ميراث العائلة": ("يدل على خير وصلة طيبة.", "قد يدل على خلاف أو طمع.", {}),
}

EXTRA["أهل"] = {
    "الأب المتوفى حيّاً": ("يدل على بركة ودعاء وتذكير بالبر والصدقة عنه.", "قد يدل على شوق وحنين، فأكثر له من الدعاء.", {}),
    "الأم المريضة": ("قد تدل على تذكير بالبر والسؤال عنها.", "تدل على قلق عليها أو تقصير في حقها.", {}),
    "الأب يعاتبك": ("عتاب لطيف يدل على نصح ينفعك.", "يدل على شعور بالتقصير تجاه الأهل أو أمر ينبغي إصلاحه.", {}),
    "الأم تحتضنك": ("بشارة رحمة وأمان وطمأنينة.", "قد تدل على حاجتك إلى حنان أو دعم.", {}),
    "ضياع أحد الوالدين": ("قد يدل على قلق عليهما، وغالباً حديث نفس.", "يدل على خوف من فقد السند أو قطيعة.", {}),
    "عودة أخ أو أخت من سفر": ("بشارة بوصل وفرح واجتماع.", "قد تدل على شوق وقلق عليه.", {}),
    "بيت الأهل القديم": ("يدل على بركة وراحة وحنين طيب.", "قد يدل على ماضٍ لم يُغلق أو خلاف قديم.", {}),
}

EXTRA["زوج"] = {
    "الرجوع إلى الزوج": ("تدل على صلح وجبر خاطر وبركة في العلاقة.", "قد تدل على ضغط أو تعلق بالماضي أو عدم حسم قرار.", {"أنثى": "للمطلقة أو المهجورة قد تدل على رغبة بالصلح أو مراجعة، فيُنصح بالاستخارة والتروي."}),
    "الرجوع إلى الخطيب": ("قد تدل على تجدد نصيب أو انكشاف سبب خلاف.", "قد تدل على تعلق قلبي أو شعور بالفراغ.", {}),
    "الشريك يتجاهلك": ("قد يدل على انشغال عابر ويعقبه قرب.", "يدل على خوف من البرود العاطفي أو قلة الاهتمام.", {}),
    "الشريك يسافر": ("قد يدل على تغيّر حال نحو الأفضل.", "قد يدل على قلق من الغياب أو الفراق.", {}),
    "تعارف على شريك جديد": ("قد يدل على باب رزق أو علاقة جديدة تأتي بالخير.", "قد يدل على قلق من تغيير أو من الانفصال.", {}),
    "الشريك يبكي": ("قد يدل على فرج وتفريج همّ.", "قد يدل على همّ يكتمه أو أمر يؤرقه.", {}),
    "الطلاق والفراق": ("قد يدل على تحرّر من عبء أو انتهاء خلاف.", "يدل على خوف من فقدان الأمان.", {}),
    "الشريك المتوفى": ("غالباً يدل على طول عمره أو تغير حاله، وليس موتاً حقيقياً.", "قد يدل على قلق شديد عليه.", {}),
}

EXTRA["أولاد"] = {
    "الطفل الضائع": ("إيجاده يدل على انفراج همّ وعودة أمر ضائع.", "يدل على قلق شديد وحرص على حمايته.", {}),
    "طفل في الماء": ("إنقاذه بشارة بخير وتخلص من خطر.", "قد يدل على خوف عليه أو ضغط مسؤولية.", {}),
    "الطفل يتكلم": ("كلامه الحسن بشارة وحكمة.", "قد يدل على رسالة تنبيه أو حاجة إلى الإصغاء له.", {}),
    "الابن المتخاصم": ("قد يدل على قرب الصلح.", "يدل على قلق من البعد العاطفي.", {}),
    "زواج الابن / الابنة": ("بشارة بفرح وقضاء حاجة.", "قد يدل على مسؤولية وتكاليف.", {}),
    "تعليم الأولاد": ("يدل على بركة وصلاح ونجاح.", "قد يدل على خوف على مستقبلهم.", {}),
    "الحمل والإنجاب بعد انتظار": ("قد يدل على قرب الفرج واستجابة دعاء.", "قد يدل على الشوق والاهتمام الشديد بالأمر.", {}),
}

EXTRA["ما ورائيات"] = {
    "الصراط": ("العبور بسلام بشارة بالثبات وحسن العاقبة.", "التعثر يدل على قلق من تقصير أو تذكير بالتوبة.", {}),
    "الموت والبعث": ("قد يدل على توبة وتجديد حياة.", "قد يدل على خوف شديد وحاجة للاستعداد الروحي.", {}),
    "رؤية النبي": ("بشارة عظيمة للصالحين إن كانت على الوجه المعروف، ومن رآه فقد رآه حقاً.", "قد يكون تنبيهاً لمراجعة الحال، والأولى الاستفتاء من عالم ثقة.", {}),
    "الدجال وأشراط الساعة": ("قد تدل على الثبات أمام فتنة.", "قد تدل على قلق من الفتن وضغط الواقع.", {}),
    "صوت من السماء": ("قد يدل على بشرى أو توجيه عند صفاء الحال.", "قد يدل على اضطراب نفسي أو ضغط، ويُعرض على عالم.", {}),
    "الأنبياء والصالحون": ("بشارة بالهداية والخير.", "قد تدل على مسؤولية أو تذكير.", {}),
    "الظلم يوم القيامة": ("قد يدل على عدل ينصفك وردّ حق.", "يدل على خوف من حقوق الناس، فيُنصح برد المظالم.", {}),
    "مسجد أو دار عبادة ممتلئة": ("تدل على بركة وجماعة وصلاح.", "قد تدل على شعور بالتقصير في العبادة.", {}),
}



# ═══════════════════════════════════════════════════════════════
# مجالات جديدة
# ═══════════════════════════════════════════════════════════════
NEW = {}

NEW["🔄 عودة وماضٍ"] = {
    "intro": "رؤى العودة إلى الماضي (شخص أو مكان أو عمل) تدل غالباً على أمر قديم يتجدد أو على حنين وتعلق، والعبرة بحال الرائي بعد الاستيقاظ وبصفاء المشهد أو كدره.",
    "psy": "غالباً تعبّر عن حنين أو مراجعة لقرار قديم أو أمر لم يُغلق نفسياً.",
    "items": {
        "الرجوع إلى وظيفة سابقة": ("يدل على عودة رزق أو علاقة أو فرصة قديمة تتجدد.", "قد يدل على حنين للماضي أو قلق من الحاضر أو عدم رضا عن العمل الحالي.", {}),
        "الرجوع إلى الزوج السابق": ("يدل على صلح وجبر خاطر، أو تجدد أمر انقطع.", "قد يدل على تعلق بالماضي وعدم حسم أو ضغط نفسي.", {"أنثى": "قد تدل على حنين أو فرصة صلح إن اقترنت بصفاء الحال، والأولى الاستخارة والتروي."}),
        "الرجوع إلى الخطيب السابق": ("قد يدل على تجدد نصيب أو انكشاف أمر خفي.", "قد يدل على تعلق قلبي أو شعور بالفراغ العاطفي.", {}),
        "لقاء حبيب سابق": ("قد يدل على خاتمة طيبة أو صلح مع الماضي.", "قد يدل على جرح لم يلتئم أو حنين مؤلم.", {}),
        "الرجوع إلى بيت قديم": ("يدل على راحة وبركة وحنين طيب.", "قد يدل على خلاف قديم أو شعور بعدم الاستقرار.", {}),
        "الرجوع إلى المدرسة أو الجامعة": ("يدل على تجدد علم أو فرصة تعلّم أو ذكرى جميلة.", "قد يدل على قلق من اختبار أو تقييم أو شعور بالنقص.", {}),
        "لقاء صديق قديم": ("يدل على خبر طيب وتجدد صحبة أو نفع منه.", "قد يدل على اشتياق أو عتاب غير مُقال.", {}),
        "عودة غائب أو مسافر": ("بشارة بفرج وجمع شمل وخبر سار.", "قد تدل على شوق وقلق على الغائب.", {}),
        "عودة قريب متوفى": ("قد تدل على بشرى أو دعاء يصله أو تذكير بالصدقة.", "قد تدل على حنين وحزن وحاجة إلى الدعاء له.", {}),
        "العودة إلى بلد الطفولة": ("تدل على حنين وبركة وصفاء.", "قد تدل على غربة أو شعور بالضياع.", {}),
        "ضياع الماضي أو النسيان": ("قد يدل على التخلص من عبء ماضٍ وبدء جديد.", "قد يدل على قلق من فقد الذكريات أو الهوية.", {}),
        "الرجوع عن قرار": ("قد يدل على مراجعة حكيمة وتصحيح مسار.", "قد يدل على تردد وندم.", {}),
        "رجوع الحق لصاحبه": ("بشارة بإنصاف ورد مظلمة.", "قد يدل على قلق من نزاع في حق.", {}),
        "إعادة امتحان أو تكرار الماضي": ("قد يدل على فرصة ثانية.", "يدل على قلق من التكرار أو من خطأ سابق.", {}),
    },
}

NEW["🕌 دين وعبادة"] = {
    "intro": "رؤى العبادة والدين من أحسن ما يُرى غالباً، وتدل على ثبات القلب أو على تنبيه لتقصير، ويُنظر فيها إلى حال الرائي وصفاء الرؤيا.",
    "psy": "تعبّر عن حال الإيمان والطمأنينة أو شعور بالتقصير.",
    "items": {
        "الصلاة في المسجد": ("بشارة ثبات وصلاح حال وقبول.", "قد تدل على تنبيه لتقصير في الصلاة.", {}),
        "فوات الصلاة": ("تنبيه لطيف لمراجعة الحال.", "يدل على شعور بالتقصير أو انشغال بالدنيا.", {}),
        "قراءة القرآن": ("بشارة علم ونور وبركة وحفظ.", "قد تدل على تقصير يحتاج تجديد صلة بالقرآن.", {}),
        "سماع الأذان": ("بشارة هداية وخبر طيب.", "قد يدل على تذكير بواجب مؤجل.", {}),
        "الصيام": ("يدل على صبر ثم فرج وأجر.", "قد يدل على كبت أو ضيق.", {}),
        "الوضوء": ("يدل على طهارة وتيسير وزوال همّ.", "إن كان الماء عكراً فقد يدل على ضيق أو تعثر.", {}),
        "الدعاء والبكاء": ("بشارة بفرج وإجابة ورحمة.", "قد يدل على ثقل همّ وحاجة إلى تفريغه.", {}),
        "الزكاة والصدقة": ("بركة وزيادة رزق وحفظ.", "تذكير بحق واجب أو بتقصير فيه.", {}),
        "الحج والعمرة": ("من أحسن الرؤى: توفيق وصلاح حال.", "قد تدل على شوق أو نية مؤجلة.", {}),
        "التوبة والرجوع إلى الله": ("بشارة بهداية وقبول.", "قد تدل على ثقل ذنب أو ندم يحتاج صدق إنابة.", {}),
        "الاستخارة": ("قد تدل على رؤية توجيه إن كان شعورك مطمئناً.", "قد تدل على قلق من القرار أو تردد.", {}),
        "تغيير الدين أو الشك فيه": ("قد تدل على بحث وتأمل ينتهي بيقين.", "قد تدل على اضطراب فكري أو وسوسة يُعالج بالعلم والتأمل.", {}),
        "الكتب الدينية": ("تدل على علم نافع وهداية.", "قد تدل على حيرة في فهم أمر.", {}),
        "شيخ أو عالم يوجهك": ("بشارة بنصيحة نافعة وهداية.", "قد يدل على تنبيه لأمر تُقصّر فيه.", {}),
    },
}

NEW["🐾 حيوانات"] = {
    "intro": "الحيوانات في الرؤيا رموز لأشخاص أو أحوال بحسب طبعها: الأسد سلطان، والكلب عدو أو خادم، والحصان عزّ، والطير رزق أو أخبار.",
    "psy": "تعبّر عن مشاعر تجاه أشخاص أو غرائز وطباع داخلية.",
    "items": {
        "الأسد": ("يدل على سلطان وهيبة، والغلبة عليه نصر.", "الخوف منه يدل على ظالم أو شدة من ذي سلطة.", {}),
        "الكلب": ("المروَّض منه يدل على صديق أو خادم وفيّ.", "العضّ أو الهجوم يدل على عدو ضعيف الدين أو أذى كلامي.", {}),
        "القط": ("قد يدل على أنس وبيت وصحبة.", "الخدش قد يدل على غدر من قريب أو خدمة غير مأمونة.", {}),
        "الحصان": ("يدل على عز وشرف ومنزلة وسفر ميسّر.", "الجموح أو السقوط عنه يدل على تعثر أو عجلة.", {}),
        "الجمل": ("يدل على صبر وسفر ورزق.", "هياجه يدل على عدو شديد أو ضيق يعقبه فرج.", {}),
        "الغنم والخرفان": ("تدل على رزق وبركة وحلال.", "الذبح أو الضياع قد يدل على همّ بسبب مال أو أهل.", {}),
        "البقر": ("تدل على خصب وسنين خير.", "الهزال يدل على شدة أو قلة رزق.", {}),
        "الذئب": ("هلاكه نجاة من ظالم.", "يدل على لص أو غادر أو ظالم.", {}),
        "الحمام": ("يدل على سكينة وبشارة ورجل صالح أو امرأة صالحة.", "الذبح أو الأذى يدل على همّ أو خسارة.", {}),
        "الصقر والنسر": ("يدل على علو وسلطان وقوة.", "قد يدل على ظالم صاحب سلطة أو همّ بسبب مسؤولية.", {}),
        "السمك": ("يدل على رزق وفير ومال حلال.", "الفاسد منه يدل على ضياع رزق.", {}),
        "الثعلب والحية الماكرة": ("إبعادها يدل على كشف مكيدة.", "يدل على مكر ومخادع.", {}),
        "الفأر": ("قد يدل على رزق صغير وخادم.", "يدل على سارق ضعيف أو فاسق أو خسارة طفيفة.", {}),
        "النحل والعسل": ("يدل على رزق حلال وعلم وشفاء.", "اللسع قد يدل على تعب يعقبه نفع.", {}),
        "الحمار": ("يدل على صبر وخدمة وكسب.", "قد يدل على جهل أو تعب في العمل.", {}),
    },
}


NEW["🌊 طبيعة وظواهر"] = {
    "intro": "ظواهر الطبيعة في الرؤيا تدل على أحوال عامة: المطر رحمة، والريح الشديدة فتنة أو شدة، والنور هداية وبشرى، والظلمة حيرة وهمّ.",
    "psy": "تعبّر عن حالة نفسية عامة من السكينة إلى الاضطراب.",
    "items": {
        "المطر": ("رحمة وخير وبركة ما لم يضر أو يُغرق.", "المطر المؤذي أو العاصف يدل على شدة أو ضرر.", {}),
        "البحر": ("يدل على سعة رزق وعلم وسلطان.", "اضطرابه يدل على فتنة أو شدة تزول بإذن الله.", {}),
        "النهر والماء الجاري": ("يدل على رزق جارٍ وعلم نافع.", "العكر أو الطوفان يدل على همّ أو فتنة.", {}),
        "الغرق": ("النجاة منه تدل على خلاص من مصيبة.", "الغرق يدل على استغراق في همّ أو دَين أو ذنب.", {}),
        "الزلزال": ("قد يدل على هزّة تنتهي بتغيير نافع.", "يدل على خوف من تحول مفاجئ أو فتنة.", {}),
        "الفيضان": ("قد يدل على كثرة الخير إن لم يضر.", "يدل على همّ مفاجئ أو سيل التزامات.", {}),
        "العاصفة": ("قد تدل على تغيير يعقبه صفاء.", "تدل على فتنة وتقلب أحوال.", {}),
        "الثلج": ("يدل على سكينة ورزق بارد لا تعب فيه.", "قد يدل على ضيق وبرود وتعثر.", {}),
        "الشمس": ("تدل على سلطان وعلم وبشرى.", "الحرّ الشديد أو الكسوف يدل على شدة أو همّ.", {}),
        "القمر": ("يدل على وزير أو عالم أو امرأة صالحة وجمال.", "خسوفه يدل على حزن أو كدر.", {}),
        "النجوم": ("تدل على علماء وهداية وعلوّ.", "سقوطها قد يدل على فقد أو تغير حال.", {}),
        "الجبل": ("يدل على سند وسلطان وثبات.", "الانهيار يدل على فقد سند أو همّ كبير.", {}),
        "الصحراء": ("قد تدل على عزلة نافعة وتأمل.", "تدل على ضيق وحيرة أو وحدة.", {}),
        "النار": ("قد تدل على سلطان أو نفع أو دفء.", "الحريق يدل على فتنة أو غضب أو خسارة.", {}),
    },
}

NEW["⚰️ موت وأموات"] = {
    "intro": "رؤية الأموات من أبواب الرؤيا المهمة: الميت إذا بدا بحال حسنة دل على حسن حاله وبشارة، وإذا طلب شيئاً فالمقصود غالباً الدعاء والصدقة.",
    "psy": "تعبّر عن حنين وحزن وأحياناً مشاعر لم تُحسم تجاه الفقد.",
    "items": {
        "رؤية ميت وهو سعيد": ("بشارة بحسن حاله وراحة ورحمة.", "قد تدل على حنين مختلط بحزن.", {}),
        "ميت يطلب منك شيئاً": ("يدل غالباً على حاجته للدعاء أو الصدقة أو قضاء دَين.", "قد يدل على تقصير في حقه أو تأنيب ضمير.", {}),
        "ميت يعطيك شيئاً": ("بشارة برزق وخير وبركة.", "قد يدل على مسؤولية أو أمانة.", {}),
        "ميت يغضب منك": ("قد يكون تنبيهاً لتصحيح أمر.", "قد يدل على شعور بالذنب أو تقصير.", {}),
        "ميت حيّ يتكلم": ("كلامه الحق صدق، وقد يكون بشارة.", "قد يدل على تذكير أو حاجة للدعاء.", {}),
        "موتك أنت": ("قد يدل على طول عمر أو توبة وانتقال إلى حال جديد.", "قد يدل على خوف أو تحول جذري أو قلق من نهاية مرحلة.", {}),
        "الجنازة والدفن": ("قد تدل على عبرة وتوبة.", "قد تدل على حزن أو قلق من فراق.", {}),
        "الكفن والمقبرة": ("قد تدل على عبرة وتذكير بالآخرة.", "قد تدل على همّ وانغلاق.", {}),
        "إحياء ميت": ("قد يدل على إحياء أمر ميت وتجدد أمل.", "قد يدل على تعلق بالماضي.", {}),
        "تحدث مع أب أو أم متوفين": ("بشارة بدعاء مستجاب وبركة وطمأنينة.", "قد تدل على اشتياق وألم فقد.", {}),
        "ميت مريض أو حزين": ("قد يدل على حاجته للدعاء والصدقة.", "قد يدل على قلق عليه أو تأنيب ضمير.", {}),
    },
}

NEW["🏡 بيت ومسكن"] = {
    "intro": "البيت في الرؤيا رمز للأهل والحال والدين والستر، وتدل أحواله (اتساعاً وضيقاً ونظافة وخراباً) على أحوال الرائي وأسرته.",
    "psy": "يعبر عن الأمان الداخلي والاستقرار العاطفي.",
    "items": {
        "بيت جديد": ("يدل على تغيير حال إلى الأفضل ورزق وسكينة.", "قد يدل على قلق من تغيير أو التزام.", {}),
        "بيت واسع": ("يدل على سعة رزق وراحة بال.", "قد يدل على مسؤولية كبيرة.", {}),
        "بيت ضيق أو مظلم": ("قد يدل على صبر يعقبه فرج.", "يدل على ضيق في الحال أو الصدر.", {}),
        "بيت قديم أو مهدم": ("قد يدل على إصلاح أمر قديم.", "يدل على همّ أو خراب أمر أو فقد سند.", {}),
        "الانتقال إلى بيت آخر": ("يدل على تغيير حميد وانتقال إلى حال أفضل.", "قد يدل على قلق من تغير أو فقد.", {}),
        "تسرب الماء أو سقوط السقف": ("قد يدل على رزق من جهة غير متوقعة.", "يدل على خلل أو همّ في الأهل.", {}),
        "الأبواب والمفاتيح": ("الباب المفتوح فرج ورزق، والمفتاح مفتاح خير وعلم.", "الباب المغلق أو ضياع المفتاح يدل على تعثر أو فوات فرصة.", {}),
        "الدخول إلى بيت غريب": ("قد يدل على حال جديد أو فرصة.", "قد يدل على خوف من مجهول.", {}),
        "بناء بيت": ("يدل على بداية مشروع أو زواج أو استقرار.", "قد يدل على تكلفة وهمّ.", {}),
        "الحريق في البيت": ("قد يدل على تنبيه ينتهي بسلام.", "يدل على فتنة في الأهل أو خسارة.", {}),
    },
}

NEW["📚 دراسة وتعليم"] = {
    "intro": "العلم في الرؤيا نور وهداية، والامتحان رمز للاختبار والابتلاء ومراجعة الحساب.",
    "psy": "تعبّر عن قلق الأداء والتقييم أو حب الارتقاء.",
    "items": {
        "النجاح في الامتحان": ("يدل على توفيق وقضاء حاجة.", "قد يدل على رغبة كبيرة في إثبات النفس.", {}),
        "الرسوب أو ضياع ورقة الإجابة": ("قد يدل على تنبيه إلى المراجعة.", "يدل على خوف من التقصير وفوات فرصة.", {}),
        "التأخر عن الدراسة": ("قد يدل على نصح بتنظيم الوقت.", "يدل على قلق من فوات فرصة.", {}),
        "الدراسة في الخارج": ("تدل على علو همّ وتوسع أفق.", "قد تدل على قلق من الغربة.", {}),
        "المعلم أو الأستاذ": ("يدل على هداية وإرشاد.", "قد يدل على خوف من المحاسبة.", {}),
        "التخرج": ("يدل على إتمام مرحلة وبشارة.", "قد يدل على قلق من المستقبل.", {}),
        "الكتب والمكتبة": ("تدل على علم وحكمة ورزق معرفي.", "قد تدل على حمل أعباء فكرية.", {}),
    },
}

NEW["🍽️ طعام وشراب"] = {
    "intro": "الطعام في الرؤيا رزق، ويُنظر إلى نوعه وطعمه وحله ومشاركته.",
    "psy": "يعبر عن الحاجة والاكتفاء والرغبة.",
    "items": {
        "الخبز": ("يدل على رزق حلال وبركة.", "العفن أو اليابس يدل على ضيق في الرزق.", {}),
        "اللحم": ("المطبوخ رزق، والنيء قد يدل على غيبة أو همّ.", "قد يدل على مرض أو مال مشوب.", {}),
        "التمر": ("يدل على رزق طيب وبركة ومال حلال.", "قد يدل على قلة نفع أو جهد.", {}),
        "العسل": ("يدل على شفاء وعلم نافع وحلاوة رزق.", "قد يدل على فتنة بالدنيا.", {}),
        "اللبن": ("يدل على فطرة وعلم وسلامة.", "قد يدل على لبس أو شبهة.", {}),
        "الأكل مع الأقارب": ("يدل على بركة ومودة.", "قد يدل على التزام اجتماعي.", {}),
        "الجوع والعطش": ("قد يدل على سعي وطلب علم ينتهي بالارتواء.", "يدل على حاجة أو قلق من نقص.", {}),
        "الفاكهة": ("تدل على رزق ونعيم ومنفعة.", "الفاسدة منها تدل على خسارة.", {}),
        "الماء الصافي": ("يدل على صفاء وحياة وصحة.", "العكر يدل على همّ وفتنة.", {}),
    },
}

NEW["👗 لباس وزينة"] = {
    "intro": "اللباس في الرؤيا ستر وحال وزينة ودين، ويدل جماله ونظافته على حسن الحال.",
    "psy": "يعبر عن صورة الذات أمام الناس.",
    "items": {
        "ثوب جديد": ("يدل على خير وستر وتجدد حال.", "قد يدل على التزام جديد.", {}),
        "ثوب ممزق": ("قد يدل على انكشاف أمر وتصحيحه.", "يدل على همّ أو فضيحة أو نقص.", {}),
        "ثوب أبيض": ("يدل على صفاء ودين ونقاء.", "قد يدل على كفن إذا اقترن بالحزن.", {}),
        "ثوب أسود": ("قد يدل على هيبة ووقار.", "قد يدل على همّ أو حزن.", {}),
        "الحذاء": ("يدل على سفر أو زوجة أو دابة.", "ضياعه قد يدل على فقد أو تعطل.", {}),
        "الخاتم": ("يدل على سلطان أو زوج أو ولد.", "ضياعه يدل على فقد أمر ثمين.", {}),
        "العطر": ("يدل على ذكر طيب وسمعة حسنة.", "قد يدل على تفاخر.", {}),
        "الساعة والوقت": ("تدل على بركة في الوقت.", "قد تدل على خوف من فوات الأوان.", {}),
        "الحجاب أو الغطاء": ("يدل على ستر وصون وحفظ.", "قد يدل على ضغط اجتماعي.", {}),
    },
}



# ═══════════════════════════════════════════════════════════════
# دمج الإضافات في القاموس الرئيسي
# ═══════════════════════════════════════════════════════════════
def _merge_db():
    for label, items in EXTRA.items():
        key = next((k for k in DB if k.split(" ", 1)[-1].startswith(label)), None)
        if key is None:
            raise KeyError(f"مجال غير موجود: {label}")
        for sym, val in items.items():
            DB[key]["items"].setdefault(sym, val)
    for cat, data in NEW.items():
        DB[cat] = data


_merge_db()

DEPTH_LIGHT = "😴 نوم خفيف (أتخيل أو أريد تحقيق شيء ما)"
DEPTH_DEEP = "🌑 نوم عميق (أحداث واضحة وجلية)"
FEEL_OK = "😊 مرتاح"
FEEL_BAD = "😟 منزعج"
FEEL_MIX = "😐 مختلط"
STATUS_OPTIONS = ["لا أريد التحديد", "أعزب / عزباء", "متزوج / ة", "مطلق / ة أو أرمل / ة", "مخطوب / ة"]


# ═══════════════════════════════════════════════════════════════
# محرك تحليل التفاصيل الإضافية (نص حر)
# كل مدخل: (كلمات مفتاحية, عنوان, دلالة, قطبية: +1 خير / -1 تحذير / 0 محايد)
# ═══════════════════════════════════════════════════════════════
LEXICON = [
    (("ابيض", "بيضاء", "ناصع"), "اللون الأبيض", "يدل على صفاء ونقاء وبشارة.", 1),
    (("اسود", "سوداء"), "اللون الأسود", "يدل على هيبة أو همّ بحسب الحال، وفي الغالب غموض وثقل.", -1),
    (("اخضر", "خضراء", "خضره"), "اللون الأخضر", "يدل على نماء ورزق ودين وراحة.", 1),
    (("احمر", "حمراء"), "اللون الأحمر", "يدل على عاطفة أو غضب أو حيوية بحسب سياق المشهد.", 0),
    (("اصفر", "صفراء"), "اللون الأصفر", "قد يدل على تعب أو مرض أو حسد.", -1),
    (("ازرق", "زرقاء"), "اللون الأزرق", "يدل على سكينة أو همّ هادئ بحسب الحال.", 0),
    (("نور", "ضوء", "مضيء", "منير"), "النور والضوء", "يدل على هداية وانفراج وبشرى.", 1),
    (("ظلام", "ظلمه", "مظلم", "عتمه"), "الظلام", "يدل على حيرة وضيق، والخروج منه بشارة.", -1),
    (("ماء صاف", "ماء نظيف", "ماء عذب", "ماء رائق"), "الماء الصافي", "يدل على صفاء ورزق وصحة.", 1),
    (("ماء عكر", "ماء وسخ", "طين"), "الماء العكر", "يدل على همّ وفتنة أو ضيق.", -1),
    (("مطر", "غيث"), "المطر", "رحمة وخير ما لم يضر.", 1),
    (("عاصفه", "ريح شديده", "اعصار"), "الريح العاصفة", "تدل على فتنة أو شدة عابرة.", -1),
    (("بكاء", "يبكي", "ابكي", "بكيت", "دموع"), "البكاء", "البكاء بلا صراخ يدل على فرج وتنفيس، والنحيب الشديد على همّ.", 1),
    (("صراخ", "صرخت", "اصرخ", "صرخه"), "الصراخ", "يدل على ضيق مكبوت أو خوف.", -1),
    (("ضحك", "يضحك", "ضحكت", "قهقه"), "الضحك", "الضحك الهادئ فرح، والقهقهة قد تدل على همّ بعد فرح.", 0),
    (("خوف", "خايف", "خفت", "رعب", "مرعوب"), "الخوف", "يدل على قلق وتوتر، وقد يتبعه أمان.", -1),
    (("امان", "طمانينه", "راحه", "سكينه", "ارتياح"), "الأمان والطمأنينة", "يدل على أمن وحسن عاقبة.", 1),
    (("سقط", "سقوط", "وقعت", "هويت"), "السقوط", "يدل على قلق من فقد مكانة أو فرصة.", -1),
    (("طيران", "طرت", "اطير", "يطير"), "الطيران", "يدل على علو همّة وتحقيق مرادات.", 1),
    (("هرب", "هروب", "اهرب", "اركض", "مطارد"), "الهروب والمطاردة", "يدل على تهرب من مسؤولية أو خوف من مواجهة.", -1),
    (("باب مفتوح", "فتحت الباب"), "الباب المفتوح", "فرج ورزق وفتح أبواب.", 1),
    (("باب مغلق", "باب مقفل", "اغلق"), "الباب المغلق", "تعثر أو تأخر في أمر.", -1),
    (("مفتاح",), "المفتاح", "مفتاح خير وعلم وفرج.", 1),
    (("بيت جديد", "منزل جديد"), "البيت الجديد", "تغيير حميد وسكينة.", 1),
    (("مهدم", "خراب", "مهجور", "قديم"), "المكان المهدم أو القديم", "همّ أو حنين إلى ماضٍ أو أمر يحتاج إصلاحاً.", -1),
    (("طريق واسع", "طريق مضيء", "طريق اخضر"), "الطريق الواسع", "يسر وتوفيق.", 1),
    (("طريق ضيق", "طريق وعر"), "الطريق الضيق", "تعب وتأخر ثم فرج.", -1),
    (("مسجد", "جامع", "كعبه", "حرم"), "المسجد والحرم", "بشارة وثبات وبركة.", 1),
    (("قران", "مصحف", "ايه", "سوره"), "القرآن", "علم ونور وطمأنينة.", 1),
    (("اذان", "صلاه", "صليت"), "الأذان والصلاة", "بشارة هداية وتوفيق.", 1),
    (("ذهب", "ذهبي"), "الذهب", "قيمة ومنزلة أو همّ زينة بحسب الحال.", 0),
    (("فضه",), "الفضة", "منزلة وجمال.", 1),
    (("نار", "حريق", "حرق"), "النار", "فتنة أو غضب، وقد تدل على سلطان.", -1),
    (("دخان",), "الدخان", "غموض وهمّ أو كلام يضلل.", -1),
    (("دم", "ينزف", "جرح"), "الدم والجرح", "همّ أو أذى، وقد يدل على مال.", -1),
    (("كلب", "كلاب"), "الكلب", "عدو ضعيف أو خادم وفيّ بحسب سلوكه.", -1),
    (("حصان", "فرس"), "الحصان", "عز وشرف وسفر.", 1),
    (("ثعبان", "افعى", "حيه"), "الحية", "عدو يتربص، وقتلها نصر.", -1),
    (("طفل", "طفله", "رضيع", "بيبي"), "الطفل", "فرج أو مسؤولية، وبحسب حاله.", 0),
    (("عجوز", "شيخ", "كبير السن", "جد", "جده"), "الشيخ الكبير", "حكمة ووقار وبركة أو نصيحة.", 1),
    (("ميت", "متوفى", "متوفي", "مات", "رحمه الله", "قبر", "جنازه"), "ذكر الميت", "يُنظر في حاله: الحسن بشارة وغيره حاجة للدعاء والصدقة.", 0),
    (("غريب", "مجهول", "لا اعرفه", "لا اعرفها"), "شخص غير معروف", "قد يدل على أمر جديد أو رسالة لم يتضح مصدرها.", 0),
    (("عطر", "رائحه طيبه", "رائحه زكيه"), "الرائحة الطيبة", "ذكر حسن وسمعة طيبة.", 1),
    (("رائحه كريهه", "رائحه نتنه", "نتن"), "الرائحة الكريهة", "تدل على غيبة أو حرام أو همّ.", -1),
    (("رجعت", "عدت", "رجوع", "عاد", "عوده", "اعاد"), "الرجوع والعودة", "عودة أمر قديم أو حنين إليه، ويُنظر إلى صفاء المشهد أو كدره.", 0),
    (("فراق", "رحل", "ودعت", "غادر", "سافر"), "الفراق والمغادرة", "انتقال من حال إلى حال أو خوف من فقد.", 0),
    (("حفل", "فرح", "عرس", "زفاف"), "الفرح والحفل", "بشارة إن كان هادئاً بلا لهو ومحرم.", 1),
    (("حزن", "حزين", "كئيب", "اكتئاب"), "الحزن", "همّ يعقبه فرج بإذن الله.", -1),
    (("غضب", "غاضب", "زعل"), "الغضب", "ضيق أو خصومة أو كبت.", -1),
    (("ورد", "زهور", "ورود", "حديقه", "جنه"), "الزهور والحدائق", "بشرى وسعة رزق.", 1),
    (("صحراء", "قفر", "عطش"), "الصحراء والعطش", "تعب وسعي أو ضيق.", -1),
    (("بحر", "موج", "شاطئ"), "البحر", "رزق وعلم وسلطان أو فتنة إن اضطرب.", 0),
    (("طفل يبكي", "رضيع يبكي"), "الطفل الباكي", "قلق أو همّ في الأهل.", -1),
    (("وحيد", "وحده", "عزله"), "الوحدة", "عزلة أو غربة أو وقت للتأمل.", -1),
]

_STOP_TOKENS = {"شخص", "مكان", "رويه", "عند", "اخر", "الي", "مع", "من", "في", "حضور", "معروف", "مجهول",
                "قريب", "اهل", "احد", "نفس", "بعد", "قبل", "كان", "كانت", "عن", "او", "ثم",
                "قديم", "قديمه", "سابق", "سابقه", "جديد", "جديده", "ماء", "خبر", "حال", "امر"}


_ALIASES = {
    "وظيفه": ("عمل", "شغل", "دوام", "شركه"), "زواج": ("عرس", "تزوج", "زفاف"), "خطيب": ("خطيبي", "مخطوب", "خطبه"),
    "زوج": ("زوجي", "زوجتي", "زوجه", "حبيبي", "حبيبتي"), "بيت": ("منزل", "دار", "شقه"), "امتحان": ("اختبار", "فحص دراسي"),
    "مال": ("فلوس", "نقود", "دراهم", "ريال"), "طفل": ("ولد", "بنت", "رضيع", "ابني", "ابنتي"),
    "رجوع": ("رجعت", "عدت", "عاد", "عوده", "ارجع", "اعود"), "عوده": ("رجعت", "عدت", "عاد", "رجوع", "ارجع", "اعود"),
    "سفر": ("رحله", "مطار", "سافرت"), "ميت": ("متوفى", "ميته", "مات"), "طائره": ("مطار",),
}


def _norm(s):
    s = re.sub(r"[ً-ْـ]", "", s or "")
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي")):
        s = s.replace(a, b)
    return s


def analyze_details(text, exclude=()):
    """يستخرج من النص الحر: دلالات الكلمات المفتاحية + رموز مرتبطة من كل المجالات + مجموع الإشارات."""
    nt = " " + _norm(text) + " "
    if not nt.strip():
        return {"hits": [], "related": [], "score": 0}
    hits, score = [], 0
    for kws, label, meaning, pol in LEXICON:
        if any(_norm(k) in nt for k in kws):
            hits.append({"label": label, "meaning": meaning, "pol": pol})
            score += pol
    related = []
    seen = set(exclude)
    for cat, data in DB.items():
        for sym in data["items"]:
            if (cat, sym) in seen:
                continue
            toks = []
            for t in re.split(r"[ /\-()،]+", _norm(sym)):
                if t.startswith("ال") and len(t) > 4:
                    t = t[2:]
                if len(t) >= 3 and t not in _STOP_TOKENS:
                    toks.append(t)
            n = sum(1 for t in set(toks) if t in nt or any(_norm(a) in nt for a in _ALIASES.get(t, ())))
            if n:
                related.append((n, cat, sym))
    related.sort(key=lambda x: -x[0])
    related = [(c, s) for _, c, s in related]
    return {"hits": hits, "related": related[:6], "score": score}


def search_symbols(query):
    """بحث في كل المجالات عن رمز بالاسم."""
    q = _norm(query).strip()
    if len(q) < 2:
        return []
    out = []
    for cat, data in DB.items():
        for sym in data["items"]:
            if q in _norm(sym):
                out.append((cat, sym))
    return out


import json
import time
import urllib.request
import urllib.error


# ═══════════════════════════════════════════════════════════════
# بيانات كونية وفلكية متقدمة لتأويل الأحلام (المنازل القمرية، الناكشاترا، أوقات الرؤيا)
# ═══════════════════════════════════════════════════════════════
DREAM_TIME_WINDOWS = [
    ("sahar", "الثلث الأخير من الليل / السحر (قبل الفجر)", 25,
     "أصدق أوقات الرؤيا في التراث المأثور لصفاء الروح وسكون الشواغل الحسية."),
    ("fajr", "بعد الفجر / الصباح الباكر", 20,
     "وقت انبلاج النور، ويميل إلى التحقق السريع والوضوح الذهني."),
    ("qailulah", "القيلولة (منتصف النهار)", 18,
     "وقت سكون الظهيرة، غالباً ما تعبر رؤياه عن وقائع قريبة أو مراجعة يومية."),
    ("early_night", "أول الليل (قبل منتصف الليل)", 10,
     "وقت أقرب لامتزاج أحداث اليوم والذاكرة القريبة بحديث النفس."),
    ("unknown", "غير محدد", 15,
     "يُعتمد في الترجيح على عمق النوم وصفاء المشهد وشعور الاستيقاظ."),
]

LUNAR_MANSION_DETAILS = {
    1: ("سعد متقلب (ناري)", "المريخ", "منزلة البدايات السريعة؛ تدل على حركة مفاجئة أو سفر أو حسم قرار مؤجل."),
    2: ("ممتزج (ترابي)", "الشمس", "منزلة الكتمان والبذور؛ ما يُرى فيها ينضج في الخفاء قبل ظهوره للعلن."),
    3: ("سعد جامع (هوائي)", "القمر", "منزلة الثريا المباركة؛ بشارة بالاجتماع والألفة وجمع الشمل والبركة."),
    4: ("قوي التثبيت (ترابي)", "الزهرة", "منزلة الدبران؛ تدل على ثبات الملك والعمل وتثبيت الأصول والعلاقات."),
    5: ("ممتزج فكري (هوائي)", "عطارد", "منزلة الهقعة؛ تحمل إشارات للسفر والتواصل وكشف الأسرار الفكرية."),
    6: ("سعد عاطفي (مائي)", "الزهرة", "منزلة الهنعة؛ ترمز إلى المودة والصلح والأفراح الأسرية والقبول."),
    7: ("سعد واسع (مائي)", "المشتري", "منزلة الذراع؛ من أصدق منازل السفر والرزق الواسع والتجارة الرابحة."),
    8: ("للطهارة والشفاء (مائي)", "القمر", "منزلة النثرة؛ تدل على تصفية الخلافات وزوال الهمّ والشفاء النفسي."),
    9: ("يقظة وحذر (ناري)", "زحل", "منزلة الطرفة؛ تنبّه الرائي من منافس أو عين حاسدة وتدعو للتحصين."),
    10: ("رفعة وجاه (ناري)", "الشمس", "منزلة الجبهة؛ تدل على المكانة والقيادة والترقية وبروز الاسم."),
    11: ("قوة ومهابة (ترابي)", "الزهرة", "منزلة الزبرة؛ تدل على تحسن المعيشة ووفرة العطاء وجني ثمار الصبر."),
    12: ("تحوّل وانتقال (ترابي)", "عطارد", "منزلة الصرفة؛ تشير إلى انصراف حال قديم وبداية دورة حياتية مختلفة."),
    13: ("عدل وحكمة (هوائي)", "المشتري", "منزلة العواء؛ بشارة برد الحقوق والتوازن والصلح بعد خصومة."),
    14: ("سعد العلو (هوائي)", "زحل", "منزلة السماك؛ ترمز إلى الارتقاء العلمي والروحي وحفظ المكانة."),
    15: ("ستر ومغفرة (هوائي)", "المشتري", "منزلة الغفر؛ من أعظم منازل الستر والتوبة والنجاة من الفضيحة والهمّ."),
    16: ("حساب وميزان (مائي)", "المريخ", "منزلة الزبانا؛ تدعو لضبط الميزان المالي والعاطفي والحذر من التسرع."),
    17: ("تتويج وعهد (مائي)", "الشمس", "منزلة الإكليل؛ تدل على الميثاق والزواج والمنصب والوفاء بالوعد."),
    18: ("مكاشفة باطنية (مائي)", "المريخ", "منزلة القلب؛ تعكس ما يعتمل في الصدر بعمق وتنبه لتطهير النية."),
    19: ("شجاعة ومواجهة (ناري)", "المشتري", "منزلة الشولة؛ تدل على الحسم والانتصار على التردد أو الخصوم."),
    20: ("نماء ورخاء (ناري)", "الزهرة", "منزلة النعائم؛ تدل على النعم الظاهرة والخيرات المادية والوفرة."),
    21: ("تأسيس واستقرار (ترابي)", "زحل", "منزلة البلدة؛ تشير إلى السكن والعمارة والاستقرار في بيت أو عمل."),
    22: ("تضحية وتجاوز (ترابي)", "زحل", "منزلة الذابح؛ تنبه إلى ضرورة التخلي عن عادة أو عبء ليتيسر الفرج."),
    23: ("سعد السعود الأعظم (هوائي)", "المشتري", "أعظم منازل السعد؛ ترفع درجة البشارة في الرؤيا وتدل على فرج شامل."),
    24: ("كشف الخفايا (هوائي)", "المريخ", "منزلة سعد الأخبية؛ تدل على انكشاف المستور أو حماية الأسرار الخاصة."),
    25: ("اختبار وصبر (مائي)", "القمر", "منزلة سعد البلع؛ تدل على هضم الضغوط والنجاة بعد ابتلاء عابر."),
    26: ("حركة وسعي (ناري)", "المريخ", "منزلة سعد الذابح/السعي؛ تدعو للمبادرة المدروسة وعدم التأجيل."),
    27: ("تفرغ وبداية نقية (مائي)", "المشتري", "منزلة الفرغ المقدم؛ تدل على تدفق الرزق والعلم وصفاء البصيرة."),
    28: ("ختام مبارك (مائي)", "زحل", "منزلة الفرغ المؤخر؛ تشير إلى إغلاق فصل قديم وبداية حصاد مستحق."),
}

NAKSHATRA_NAMES = [
    "أشويني (Ashwini)", "بهاراني (Bharani)", "كريتيكا (Krittika)", "روهيني (Rohini)",
    "مريغاشيرا (Mrigashira)", "أردرا (Ardra)", "بونارفاسو (Punarvasu)", "بوشيا (Pushya)",
    "أشليشا (Ashlesha)", "ماغا (Magha)", "بورفا فالغوني (Purva Phalguni)", "أوتارا فالغوني (Uttara Phalguni)",
    "هاستا (Hasta)", "شيترا (Chitra)", "سواتي (Swati)", "فيشاخا (Vishakha)",
    "أنورادها (Anuradha)", "جييشتا (Jyeshtha)", "مولا (Mula)", "بورفا أشادها (Purva Ashadha)",
    "أوتارا أشادها (Uttara Ashadha)", "شرافانا (Shravana)", "دهانيشتا (Dhanishta)", "شاتابيشا (Shatabhisha)",
    "بورفا بهادرا (Purva Bhadrapada)", "أوتارا بهادرا (Uttara Bhadrapada)", "ريفاتي (Revati)",
]

DREAM_DASHA_LORDS = [
    "كيتو (Ketu - الجذور والكارما)",
    "الزهرة (Venus - العلاقات والرخاء)",
    "الشمس (Sun - الروح والقيادة)",
    "القمر (Moon - العقل والمشاعر)",
    "المريخ (Mars - الطاقة والصراع)",
    "راهو (Rahu - الشغف والتطور)",
    "المشتري (Jupiter - الحكمة والثروة)",
    "زحل (Saturn - العدالة والكارما الثقيلة)",
    "عطارد (Mercury - الفكر والاتصال)",
]

DREAM_VEDIC_SIGNS = [
    "الحمل (Mesha)", "الثور (Vrishabha)", "الجوزاء (Mithuna)", "السرطان (Karka)",
    "الأسد (Simha)", "العذراء (Kanya)", "الميزان (Tula)", "العقرب (Vrischika)",
    "القوس (Dhanu)", "الجدي (Makara)", "الدلو (Kumbha)", "الحوت (Meena)",
]


def _calculate_arabic_abjad(text):
    return sum(ABJAD_DICT.get(ch, 0) for ch in (text or ""))


def _reduce_dream_to_22(num):
    num = abs(int(num))
    while num > 22:
        num = sum(int(d) for d in str(num))
    return 22 if num == 0 else num


def compute_dream_cosmic_profile(name, mother_name, birth_date_str, dream_date_str, dream_time_id, pairs, notes, depth, feeling, lexicon_score):
    name_abjad = _calculate_arabic_abjad((name or "") + (mother_name or ""))
    symbols_text = " ".join(sym for _, sym in pairs)
    symbols_abjad = _calculate_arabic_abjad(f"{symbols_text} {notes or ''}")
    dream_abjad_total = (name_abjad + symbols_abjad) or 78

    mod_12 = ((dream_abjad_total - 1) % 12) + 1
    zodiac = ZODIAC_MAP.get(mod_12, "الحمل")
    zodiac_degree = (dream_abjad_total % 30) or 30
    mansion_num = (dream_abjad_total % 28) or 28
    mansion_name = LUNAR_MANSIONS.get(mansion_num, "الشرطان")
    mansion_nature, mansion_planet, mansion_dream_meaning = LUNAR_MANSION_DETAILS.get(mansion_num, LUNAR_MANSION_DETAILS[1])

    mod_4 = (dream_abjad_total % 4) or 4
    elements = {
        1: "ناري (حار يابس — دلالة سرعة ومبادرة)",
        2: "ترابي (بارد يابس — دلالة ثبات ومال وأصول)",
        3: "هوائي (حار رطب — دلالة فكر وسفر وأخبار)",
        4: "مائي (بارد رطب — دلالة مشاعر وحدس وصفاء)",
    }
    missing_elements = {
        1: "الماء (تحتاج الرؤيا إلى تهدئة الانفعال والتأمل قبل الحكم)",
        2: "الهواء (تحتاج الرؤيا إلى مرونة وحوار وتوسيع النظرة)",
        3: "التراب (تحتاج الرؤيا إلى ترسيخ الخطط على أرض الواقع)",
        4: "النار (تحتاج الرؤيا إلى عزيمة ومبادرة لتحريك السكون)",
    }

    d_str_clean = (dream_date_str or "").strip()
    d_obj = None
    for fmt in ("%Y-%m", "%Y-%m-%d"):
        try:
            d_obj = datetime.strptime(d_str_clean, fmt)
            break
        except Exception:
            continue
    if d_obj is None:
        d_obj = datetime.now()

    y, m, d = d_obj.year, d_obj.month, 1
    if m <= 2:
        y -= 1
        m += 12
    A = y // 100
    B = 2 - A + (A // 4)
    jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + B - 1524.5
    ayanamsa = 23.85 + (d_obj.year - 2000 + d_obj.month / 12.0) * (50.27 / 3600.0)
    moon_approx = (218.316 + 13.176396 * (jd - 2451545.0)) % 360
    moon_sidereal = (moon_approx - ayanamsa) % 360
    moon_sign_idx = int(moon_sidereal // 30) % 12
    nakshatra_idx = int(moon_sidereal // (360.0 / 27.0)) % 27
    ruler_idx = nakshatra_idx % 9

    birth_bonus = 0
    if birth_date_str:
        birth_bonus = sum(int(part) for part in birth_date_str.split("-") if part.isdigit())
    dream_arcana = _reduce_dream_to_22((d_obj.year % 22) + d_obj.month + (dream_abjad_total % 99) + (birth_bonus % 22))
    dream_arcana_desc = MasterKarmicEngineWithAntardasha.ENERGY_MEANINGS.get(dream_arcana, "طاقة أكاشية متفردة.")

    tw = next((w for w in DREAM_TIME_WINDOWS if w[0] == dream_time_id), DREAM_TIME_WINDOWS[-1])
    reliability = tw[2] + (35 if depth == DEPTH_DEEP else 12)
    if feeling == FEEL_OK:
        reliability += 25
    elif feeling == FEEL_MIX:
        reliability += 16
    else:
        reliability += 18
    reliability += min(15, max(0, 8 + lexicon_score * 2))
    reliability = min(98, max(25, reliability))

    if reliability >= 78:
        reliability_label = "درجة صدق ووضوح عالية (رؤيا معتبرة)"
    elif reliability >= 55:
        reliability_label = "درجة دلالة متوسطة (تمزج الرمز بحديث النفس)"
    else:
        reliability_label = "طغيان الطابع النفسي (أقرب لحديث النفس)"

    if mod_4 == 1:
        timing_horizon = "تحقق قريب المدى (أيام إلى بضعة أسابيع) لطبيعة العنصر الناري المتسارعة."
    elif mod_4 == 3:
        timing_horizon = "تحقق عبر خبر أو تواصل في المدى القريب–المتوسط (أسابيع)."
    elif mod_4 == 4:
        timing_horizon = "تدرّج عاطفي وحدسي متوسط المدى (من شهر إلى ثلاثة أشهر)."
    else:
        timing_horizon = "ترسّخ طويل الأمد يرتبط ببناء واقعي أو تحول مستقر (موسمي)."

    dom_short = elements[mod_4].split("(")[0].strip()
    miss_short = missing_elements[mod_4].split("(")[0].strip()
    if birth_date_str or mother_name:
        element_harmony = f"بتقاطع اسم الرائي ({name}) مع رموز الحلم في برج {zodiac}، يظهر رنين {dom_short} يتطلب موازنة عنصر {miss_short}."
    else:
        element_harmony = f"تتسم طاقة الحلم بكونها ذات طبع {dom_short} في المنزلة القمرية ({mansion_name})."

    prescriptions = {
        1: "الإكثار من اسم الله (يا سلام، يا حفيظ) وقراءة سورة الشرح وآية الكرسي لتهدئة الطبع الناري.",
        2: "قراءة سورة الواقعة أو الفاتحة سبعاً مع الصدقة الخفية لتليين الثقل الترابي وفتح الرزق.",
        3: "المداومة على المعوذتين وسورة يس عند الصباح لتثبيت الخواطر الهوائية.",
        4: "قراءة سورة البقرة أو خواتيمها وأذكار النوم على طهارة لتصفية الرؤى المائية.",
    }

    return {
        "dream_abjad_total": dream_abjad_total,
        "name_abjad": name_abjad,
        "symbols_abjad": symbols_abjad,
        "zodiac": zodiac,
        "zodiac_degree": zodiac_degree,
        "mansion_num": mansion_num,
        "mansion_name": mansion_name,
        "mansion_nature": mansion_nature,
        "mansion_planet": mansion_planet,
        "mansion_dream_meaning": mansion_dream_meaning,
        "dominant_element": elements[mod_4],
        "missing_element": missing_elements[mod_4],
        "element_harmony": element_harmony,
        "dream_arcana": dream_arcana,
        "dream_arcana_desc": dream_arcana_desc,
        "vedic_moon_sign": DREAM_VEDIC_SIGNS[moon_sign_idx],
        "nakshatra_name": NAKSHATRA_NAMES[nakshatra_idx],
        "vedic_ruler": DREAM_DASHA_LORDS[ruler_idx],
        "dream_time_label": tw[1],
        "dream_time_desc": tw[3],
        "reliability_score": reliability,
        "reliability_label": reliability_label,
        "timing_horizon": timing_horizon,
        "spiritual_prescription": prescriptions[mod_4],
    }


def _build_fallback_cosmic_synthesis(name, gender, status, cat, cls, entries, related, hits, cosmic):
    all_syms = entries + related
    sym_names = "، ".join(s["symbol"] for s in all_syms) or "السياق العام للمنام"
    cat_clean = cat.split(" ", 1)[-1] if " " in cat else cat

    if all_syms:
        sym_details = "\n".join(f"• {s['symbol']}: {s['meaning'].replace(chr(10), ' ')}" for s in all_syms)
    else:
        sym_details = "• تم الاعتماد على دلالة المجال العام والبصمة الكونية للرؤيا."

    status_txt = f" ({status})" if status != STATUS_OPTIONS[0] else ""
    return {
        "source": "cosmic-engine",
        "executive_synthesis": (
            f"يا {name}، عند دمج الرموز المرئية ({sym_names}) مع معطيات مجال «{cat_clean}» وتصنيف الرؤيا ({cls})، "
            f"يظهر أن المنام لا يقف عند مجرد حدث عابر، بل يشكل منظومة دلالية متكاملة. تشير القراءة التركيبية إلى أن العقل الباطن "
            f"والرسالة الرمزية يلتقيان عند نقطة تحوّل مرتبطة بمسارك الحالي{status_txt}، حيث تتآلف الرموز الكلاسيكية مع ترددات الجمل الكبير "
            f"والمنزلة القمرية ({cosmic['mansion_name']}) لترسم ملامح المرحلة القادمة."
        ),
        "classical_tradition_reading": (
            f"وفق أصول التعبير عند ابن سيرين والنابلسي وابن شاهين، تُوزن الرؤيا بحال الرائي أولاً ثم بخواتيم المشهد:\n"
            f"{sym_details}\nوعليه، فإن اجتماع هذه الرموز في وقت ({cosmic['dream_time_label']}) يرجح كفة الدلالة الواقعية بنسبة ({cosmic['reliability_score']}%)."
        ),
        "cosmic_and_vedic_alignment": (
            f"على المستوى الفلكي الفيدي، يقع رصد القمر السديري عند وقوع الرؤيا في برج {cosmic['vedic_moon_sign']} ضمن منزلة ناكشاترا "
            f"({cosmic['nakshatra_name']}) تحت حكم كوكب {cosmic['vedic_ruler']}. وبالتوازي مع المنزلة القمرية العربية رقم "
            f"({cosmic['mansion_num']}: {cosmic['mansion_name']} — {cosmic['mansion_nature']})، فإن دلالة هذه المنزلة تؤكد: "
            f"{cosmic['mansion_dream_meaning']} كما تحمل الرؤيا طاقة الأركانا #{cosmic['dream_arcana']} ({cosmic['dream_arcana_desc']})."
        ),
        "letter_science_and_elements": (
            f"بلغ المجموع العددي بحساب الجمل الكبير للرؤيا والاسم ({cosmic['dream_abjad_total']}) — حيث حمل الاسم قيمة ({cosmic['name_abjad']}) "
            f"والرموز قيمة ({cosmic['symbols_abjad']}). يستقر الطالع الحرفي للرؤيا في الدرجة ({cosmic['zodiac_degree']}) من برج {cosmic['zodiac']}، "
            f"بطبع غالب هو ({cosmic['dominant_element']}). ولإتمام التوازن الطاقي يُنصح بتقوية العنصر المكمل: {cosmic['missing_element']}."
        ),
        "psychological_archetypes": (
            f"من زاوية علم النفس التحليلي والأنماط الأولية، يعكس هذا المنام حواراً داخلياً بين الرغبة في الأمان والوضوح وبين مخاوف المرحلة الراهنة "
            f"في محور «{cat_clean}». إن استحضار هذه الصور في الوعي الليلي يمثل محاولة من الذات العميقة لإعادة ترتيب الأولويات وتحويل التوتر الكامن إلى وعي عملي."
        ),
        "manifestation_timeline": (
            f"تشير المعطيات الكونية ({cosmic['timing_horizon']}) مع وزن موثوقية ({cosmic['reliability_score']}% — {cosmic['reliability_label']}) "
            f"إلى أن الأثر العملي أو البوادر الملموسة لهذا المنام تتكشف تدريجياً تبعاً لسعيك الشخصي ويقظتك للتفاصيل دون تعجّل."
        ),
        "spiritual_and_practical_guidance": [
            cosmic["spiritual_prescription"],
            "تدوين هذا المنام وملاحظة أي إشارات متكررة خلال الأيام السبعة التالية قبل اتخاذ قرارات جذرية.",
            "الموازنة بين الأخذ بالأسباب العملية في اليقظة والالتزام بأذكار النوم على طهارة.",
        ],
        "key_warnings_and_opportunities": [
            f"الفرصة الكامنة: الاستفادة من طاقة الأركانا #{cosmic['dream_arcana']} والمنزلة ({cosmic['mansion_name']}) في تنظيم مسارك بوضوح.",
            f"نقطة الانتباه: {cosmic['missing_element']}.",
        ],
    }


def generate_ai_dream_synthesis(name, gender, status, cat, cls, feeling, depth, entries, related, hits, notes, cosmic):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return _build_fallback_cosmic_synthesis(name, gender, status, cat, cls, entries, related, hits, cosmic)

    prompt_payload = {
        "dreamer": {"name": name, "gender": gender, "status": status},
        "context": {"category": cat, "classification": cls, "feeling": feeling, "depth": depth, "narrative": notes},
        "symbols": [{"symbol": s["symbol"], "cat": s["cat"], "meaning": s["meaning"]} for s in (entries + related)],
        "lexicon_hits": hits,
        "cosmic_data": cosmic,
    }
    system_prompt = (
        "أنت باحث واستشاري خبير في علوم تفسير الأحلام التراثية (ابن سيرين، النابلسي، ابن شاهين) "
        "وعلم الحرف والجفر والمنازل القمرية والتنجيم الهندي الفيدي وسجلات الأكاشا وعلم النفس التحليلي. "
        "أعد JSON عربياً فقط يحتوي المفاتيح: executive_synthesis, classical_tradition_reading, "
        "cosmic_and_vedic_alignment, letter_science_and_elements, psychological_archetypes, "
        "manifestation_timeline (نصوص مفصلة وعميقة), spiritual_and_practical_guidance (مصفوفة من 4 نقاط), "
        "key_warnings_and_opportunities (مصفوفة من 3 نقاط). استخدم الأرقام الكونية المزوّدة بدقة دون اختلاق."
    )
    body = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": json.dumps(prompt_payload, ensure_ascii=False)}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "thinkingConfig": {"thinkingLevel": "LOW"},
        },
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent?key={api_key}"
    payload_bytes = json.dumps(body).encode("utf-8")
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                url,
                data=payload_bytes,
                headers={"Content-Type": "application/json", "User-Agent": "aistudio-build"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            text_out = raw["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(text_out)
            parsed["source"] = "gemini"
            return parsed
        except urllib.error.HTTPError as exc:
            if attempt == 0 and exc.code in (429, 503):
                time.sleep(0.8)
                continue
            return _build_fallback_cosmic_synthesis(name, gender, status, cat, cls, entries, related, hits, cosmic)
        except Exception:
            if attempt == 0:
                time.sleep(0.8)
                continue
            return _build_fallback_cosmic_synthesis(name, gender, status, cat, cls, entries, related, hits, cosmic)
    return _build_fallback_cosmic_synthesis(name, gender, status, cat, cls, entries, related, hits, cosmic)


# ═══════════════════════════════════════════════════════════════
# محرك التفسير المدمج
# ═══════════════════════════════════════════════════════════════
def classify(depth, feeling):
    if depth == DEPTH_LIGHT:
        return ("حديث نفس", "نوم خفيف يوحي بأن المنام انعكاس لما يشغل البال أو لما تتمناه، ويُعدّ ضعيف الدلالة في أصول التعبير، والأقرب أن يُقرأ نفسياً لا غيبياً.")
    if feeling == FEEL_OK:
        return ("رؤيا صالحة محتملة", "نوم عميق وأحداث جلية مع ارتياح بعد الاستيقاظ، وهذه من علامات الرؤيا الصادقة المبشِّرة، ويُنظر في رموزها بعناية.")
    if feeling == FEEL_BAD:
        return ("حُلم مكروه / تنبيه", "نوم عميق وأحداث واضحة مع انزعاج بعد الاستيقاظ؛ وهذا يُصنَّف غالباً «حُلماً» يُكرَه، قد يكون من تهويل الشيطان أو تنبيهاً لأمر يُحذَر منه، ولا يضرّ صاحبه إن التزم آداب الحُلم.")
    return ("رؤيا مختلطة الدلالة", "نوم عميق مع شعور مختلط، ما يدل على احتمال أن تحمل الرؤيا بشارة وتنبيهاً معاً.")


def status_note(cat, status, gender):
    if status == STATUS_OPTIONS[0]:
        return ""
    relevant = any(w in cat for w in ("زواج", "زوج", "عودة", "أولاد"))
    if not relevant:
        return ""
    notes = {
        "أعزب / عزباء": "وبما أنك غير متزوج(ة) فالأقرب أن تتصل الرؤيا بنصيب أو ارتباط أو علاقة قادمة أو بحنين لأمر سابق.",
        "متزوج / ة": "وبما أنك متزوج(ة) فالأقرب أن تتصل الرؤيا بأحوال العلاقة الزوجية والأسرة وتجدد المودة أو معالجة خلاف.",
        "مطلق / ة أو أرمل / ة": "وبحالتك فقد تتصل الرؤيا بمراجعة الماضي أو بمرحلة جديدة، والأولى التروي وعدم بناء قرار مصيري على المنام وحده.",
        "مخطوب / ة": "وبما أنك مخطوب(ة) فقد تتصل الرؤيا بحال الخطبة والاستعداد للارتباط والقلق المصاحب له.",
    }
    return notes.get(status, "")


def interpret(name, gender, status, main_cat, pairs, depth, feeling, notes,
              dream_date_str=None, dream_time_id="sahar", mother_name="", birth_date_str="", use_ai=True):
    cls, cls_desc = classify(depth, feeling)
    analysis = analyze_details(notes, exclude=pairs)
    entries = []

    def make_entry(cat, sym, from_text=False):
        good, bad, gnote = DB[cat]["items"][sym]
        if depth == DEPTH_LIGHT:
            meaning = f"من حيث الرمز: {good} أما في سياق نوم خفيف فهي أقرب إلى انعكاس نفسي: {DB[cat]['psy']}"
            tone = "neutral"
        elif feeling == FEEL_OK:
            meaning, tone = good, "good"
        elif feeling == FEEL_BAD:
            meaning, tone = bad, "warn"
        else:
            meaning, tone = f"بالوجه الحسن: {good}\nوبالوجه الآخر: {bad}", "mix"
        return {"symbol": sym, "cat": cat, "meaning": meaning, "tone": tone,
                "gender": gnote.get(gender, ""), "from_text": from_text}

    for cat, sym in pairs:
        entries.append(make_entry(cat, sym))
    related_entries = [make_entry(c, s, True) for c, s in analysis["related"]]

    sc = analysis["score"]
    cat_name = main_cat.split(" ", 1)[-1]
    if depth == DEPTH_LIGHT:
        summary = (f"يا {name}، يغلب على هذا المنام أنه حديث نفس ناتج عن انشغالك بمجال «{cat_name}». "
                   "الأنسب الاستفادة منه كمرآة لمشاعرك وتطلعاتك، دون ترتيب قرارات مصيرية عليه.")
    elif feeling == FEEL_OK:
        summary = (f"يا {name}، رموز منامك في مجال «{cat_name}» تميل إلى البشارة والخير بإذن الله، "
                   "خاصة أنك استيقظت مرتاحاً. الأولى حمد الله وكتمان الرؤيا إلا عمّن تثق بنصحه، وحسن الظن بالله.")
    elif feeling == FEEL_BAD:
        summary = (f"يا {name}، رموز منامك في مجال «{cat_name}» تحمل تنبيهاً أكثر من كونها بشارة. "
                   "والأصل أنها لا تضر إن التزمت آداب الحُلم المكروه أدناه، فلا تجعلها مصدر قلق.")
    else:
        summary = (f"يا {name}، منامك في مجال «{cat_name}» يجمع بين البشرى والتنبيه؛ "
                   "فخذ منه الحذر دون خوف، وتفاءل بالخير.")
    if depth == DEPTH_DEEP and analysis["hits"]:
        if sc >= 2:
            summary += " وتفاصيل المشهد التي ذكرتها (ألوان وأحوال) مالت في مجملها إلى الخير، وهذا يقوّي وجه البشارة."
        elif sc <= -2:
            summary += " وتفاصيل المشهد التي ذكرتها مالت في مجملها إلى الكدر والتحذير، فيُنصح بالتحصين والحذر وعدم الاستعجال."
        else:
            summary += " وتفاصيل المشهد التي ذكرتها متوازنة الدلالة، فيُترك الحكم لمجموع الرموز وحالك بعد الاستيقاظ."
    sn = status_note(main_cat, status, gender)
    if sn:
        summary += " " + sn

    etiquette = []
    if depth == DEPTH_DEEP and feeling in (FEEL_BAD, FEEL_MIX):
        etiquette = [
            "الاستعاذة بالله من الشيطان الرجيم.",
            "النفث عن اليسار ثلاثاً بلا ريق.",
            "التحوّل عن الجنب الذي كنت عليه.",
            "عدم إخبار أحد بها، فلن تضرّك بإذن الله.",
            "الوضوء والصلاة ركعتين إن تيسّر، والمحافظة على أذكار النوم.",
        ]
    elif depth == DEPTH_DEEP and feeling == FEEL_OK:
        etiquette = [
            "حمد الله على الرؤيا الطيبة.",
            "عدم قصّها إلا على عالم أو ناصح أو حبيب.",
            "حسن الظن بالله والعمل بما فيه الخير.",
        ]

    d_str = (dream_date_str or datetime.now().strftime("%Y-%m"))[:7]
    cosmic = compute_dream_cosmic_profile(
        name, mother_name, birth_date_str, d_str, dream_time_id, pairs, notes, depth, feeling, sc
    )
    if use_ai:
        synthesis = generate_ai_dream_synthesis(
            name, gender, status, main_cat, cls, feeling, depth, entries, related_entries, analysis["hits"], notes, cosmic
        )
    else:
        synthesis = _build_fallback_cosmic_synthesis(
            name, gender, status, main_cat, cls, entries, related_entries, analysis["hits"], cosmic
        )

    return {
        "name": name, "gender": gender, "status": status, "cat": main_cat, "depth": depth, "feeling": feeling,
        "dream_date": d_str, "dream_time_id": dream_time_id, "mother_name": mother_name, "birth_date": birth_date_str,
        "class": cls, "class_desc": cls_desc, "intro": DB[main_cat]["intro"],
        "entries": entries, "related": related_entries, "hits": analysis["hits"], "score": sc,
        "summary": summary, "etiquette": etiquette, "notes": notes,
        "cosmic": cosmic, "synthesis": synthesis,
        "time": datetime.now().strftime("%Y-%m-%d  %H:%M"),
    }


# ═══════════════════════════════════════════════════════════════
# التقرير القابل للطباعة (موسّع: ذكاء اصطناعي + رموز + بيانات كونية)
# ═══════════════════════════════════════════════════════════════
def build_dream_report_html(r):
    e = html.escape
    colors = {"good": "#14532D", "warn": "#9A3412", "mix": "#B45309", "neutral": "#475569"}

    def item_block(it):
        g = f'<div class="gnote">ملاحظة حسب الجنس: {e(it["gender"])}</div>' if it["gender"] else ""
        cat_name = e(it["cat"].split(" ", 1)[-1])
        return (f'<div class="symbol-card" style="border-right-color:{colors[it["tone"]]}">'
                f'<div class="symbol-head"><h4>{e(it["symbol"])}</h4><span class="symbol-cat">{cat_name}</span></div>'
                f'<p>{e(it["meaning"]).replace(chr(10), "<br>")}</p>{g}</div>')

    rows = "".join(item_block(it) for it in r["entries"])
    eti = ""
    if r["etiquette"]:
        eti = "<h3>الآداب النبوية والممارسات المأثورة بعد الرؤيا</h3><ul class='clean-list'>" + "".join(f"<li>{e(x)}</li>" for x in r["etiquette"]) + "</ul>"

    status_row = f'<tr><td class="k">الحالة الاجتماعية</td><td>{e(r["status"])}</td></tr>' if r["status"] != STATUS_OPTIONS[0] else ""
    birth_row = f'<tr><td class="k">تاريخ الميلاد المرتبط</td><td>{e(r.get("birth_date", ""))}</td></tr>' if r.get("birth_date") else ""

    c = r["cosmic"]
    s = r["synthesis"]
    badge_text = "تحليل مدمج: الذكاء الاصطناعي + الرموز الكونية" if s.get("source") == "gemini" else "تحليل كوني وأبجدي مدمج"

    guidance_html = "".join(f"<li>{e(item)}</li>" for item in s.get("spiritual_and_practical_guidance", []))
    warn_opp_html = "".join(f"<li>{e(item)}</li>" for item in s.get("key_warnings_and_opportunities", []))

    return f"""<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">
<title>التقرير التحليلي الشامل لتفسير الرؤيا - {e(r["name"])}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Cairo:wght@400;600;700&display=swap');
*{{box-sizing:border-box}}
body{{font-family:'Cairo','Tahoma',sans-serif;background:#F7F4EE;color:#1C1917;margin:0;padding:24px;direction:rtl}}
.sheet{{max-width:900px;margin:auto;background:#fff;border:1px solid #D6CEBE;border-radius:12px;padding:36px 40px;box-shadow:0 12px 36px rgba(28,25,23,.08)}}
.doc-header{{text-align:center;border-bottom:2px solid #1E3A8A;padding-bottom:18px;margin-bottom:24px}}
.doc-kicker{{font-size:12px;color:#78350F;font-weight:600;margin-bottom:6px}}
h1{{font-family:'Amiri',serif;color:#1E3A8A;margin:0 0 6px;font-size:32px}} .sub{{color:#57534E;font-size:13px}}
h3{{font-family:'Amiri',serif;color:#1E3A8A;border-bottom:1px solid #E7E5E4;padding-bottom:6px;margin-top:28px;margin-bottom:12px;font-size:21px}}
.data-table{{width:100%;border-collapse:collapse;font-size:14px;margin-bottom:12px}}
.data-table th,.data-table td{{border:1px solid #E7E5E4;padding:9px 12px;text-align:right;vertical-align:top}}
.data-table th{{background:#FBF9F5;color:#1E3A8A;font-weight:700}}
.data-table td.k{{background:#FBF9F5;width:30%;font-weight:700;color:#44403C}}
.cosmic-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:14px 0 20px}}
.cosmic-cell{{border:1px solid #E7E5E4;background:#FBF9F5;border-radius:8px;padding:12px 14px;page-break-inside:avoid}}
.cosmic-label{{font-size:12px;color:#78716C;margin-bottom:4px}}
.cosmic-val{{font-size:15px;font-weight:700;color:#1E3A8A;line-height:1.5}}
.cosmic-sub{{font-size:12px;color:#57534E;margin-top:4px;line-height:1.5}}
.meter-box{{background:#FBF9F5;border:1px solid #D6CEBE;border-radius:8px;padding:14px 18px;margin:14px 0}}
.meter-top{{display:flex;justify-content:space-between;font-weight:700;font-size:14px;margin-bottom:8px}}
.meter-track{{height:10px;background:#E7E5E4;border-radius:999px;overflow:hidden}}
.meter-fill{{height:100%;background:linear-gradient(90deg,#1E3A8A,#78350F)}}
.symbol-card{{border:1px solid #E7E5E4;border-right:4px solid #1E3A8A;background:#FAFAF9;padding:12px 16px;margin:10px 0;border-radius:8px;page-break-inside:avoid}}
.symbol-head{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px}}
.symbol-head h4{{margin:0;color:#1C1917;font-size:16px}} .symbol-cat{{font-size:12px;color:#78716C}}
.symbol-card p{{margin:0;line-height:1.9;font-size:14px;color:#292524}} .gnote{{margin-top:6px;font-size:13px;color:#1E3A8A;font-weight:600}}
.narrative-box{{background:#FBF9F5;border:1px solid #E7E5E4;border-radius:8px;padding:14px 18px;line-height:1.95;font-size:15px}}
.ai-section{{background:#fff;border:1px solid #E7E5E4;border-radius:8px;padding:14px 18px;margin-bottom:12px;page-break-inside:avoid}}
.ai-title{{font-weight:700;color:#78350F;font-size:15px;margin-bottom:6px}}
.ai-body{{margin:0;line-height:1.95;font-size:14.5px;color:#292524;white-space:pre-line}}
.summary-box{{background:#F0F4FA;border:1px solid #BFDBFE;border-radius:8px;padding:16px 20px;line-height:1.95;font-size:15px;color:#1E293B}}
.clean-list{{margin:8px 0 0;padding-right:20px}} .clean-list li{{line-height:1.9;font-size:14px;margin-bottom:4px}}
.foot{{margin-top:30px;font-size:12px;color:#78716C;text-align:center;border-top:1px dashed #D6CEBE;padding-top:14px;line-height:1.85}}
.btn{{display:block;margin:0 auto 16px;background:#1E3A8A;color:#fff;border:0;border-radius:8px;padding:10px 28px;font-family:inherit;font-size:15px;font-weight:600;cursor:pointer}}
@media print{{.btn{{display:none}} body{{padding:0;background:#fff}} .sheet{{border:0;box-shadow:none;padding:12px}}}}
</style></head><body>
<button class="btn" onclick="window.print()">🖨️ طباعة التقرير المفصّل أو حفظه PDF</button>
<div class="sheet">
  <div class="doc-header">
    <div class="doc-kicker">{e(badge_text)} · ميثاق الرؤى والبيانات الكونية</div>
    <h1>🌙 التقرير التحليلي الشامل لتفسير الرؤيا</h1>
    <div class="sub">تاريخ الإصدار: {e(r["time"])} · تاريخ الرؤيا (السنة والشهر): {e(r["dream_date"][:7])}</div>
  </div>
  <h3>أولاً: البطاقة التعريفية للرائي وظروف المنام</h3>
  <table class="data-table">
    <tr><td class="k">اسم الرائي</td><td>{e(r["name"])}</td></tr>
    <tr><td class="k">الجنس</td><td>{e(r["gender"])}</td></tr>
    {status_row}{birth_row}
    <tr><td class="k">مجال الرؤيا الأساسي</td><td>{e(r["cat"])}</td></tr>
    <tr><td class="k">تاريخ الرؤيا (السنة والشهر)</td><td>{e(r["dream_date"][:7])}</td></tr>
    <tr><td class="k">وقت المنام المرجّح</td><td>{e(c["dream_time_label"])}</td></tr>
    <tr><td class="k">التصنيف التأويلي</td><td><b>{e(r["class"])}</b> — {e(r["class_desc"])}</td></tr>
  </table>
  <div class="meter-box">
    <div class="meter-top"><span>ميزان صدق الرؤيا وصفاء الإشارة الكونية</span><span>{c["reliability_score"]}% — {e(c["reliability_label"])}</span></div>
    <div class="meter-track"><div class="meter-fill" style="width:{c['reliability_score']}%"></div></div>
    <div class="cosmic-sub">{e(c["dream_time_desc"])}</div>
  </div>
  <h3>ثانياً: البصمة الكونية وعلم الحرف والبيانات الفلكية القديمة</h3>
  <div class="cosmic-grid">
    <div class="cosmic-cell"><div class="cosmic-label">حساب الجمل الكبير للرؤيا</div><div class="cosmic-val">{c["dream_abjad_total"]}</div><div class="cosmic-sub">الاسم: {c["name_abjad"]} · الرموز: {c["symbols_abjad"]}</div></div>
    <div class="cosmic-cell"><div class="cosmic-label">الطالع الحرفي للرؤيا</div><div class="cosmic-val">الدرجة {c["zodiac_degree"]} — برج {e(c["zodiac"])}</div><div class="cosmic-sub">تردد الحروف الكلي</div></div>
    <div class="cosmic-cell"><div class="cosmic-label">المنزلة القمرية الحاكمة</div><div class="cosmic-val">{c["mansion_num"]}. {e(c["mansion_name"])}</div><div class="cosmic-sub">{e(c["mansion_nature"])} · كوكب {e(c["mansion_planet"])}</div></div>
    <div class="cosmic-cell"><div class="cosmic-label">الطبع الغالب والمكمل</div><div class="cosmic-val">{e(c["dominant_element"].split("(")[0].strip())}</div><div class="cosmic-sub">{e(c["missing_element"])}</div></div>
    <div class="cosmic-cell"><div class="cosmic-label">الرصد الفيدي (القمر السديري)</div><div class="cosmic-val">{e(c["vedic_moon_sign"])}</div><div class="cosmic-sub">ناكشاترا: {e(c["nakshatra_name"])} · الحاكم: {e(c["vedic_ruler"])}</div></div>
    <div class="cosmic-cell"><div class="cosmic-label">أركانا مصفوفة القدر للرؤيا</div><div class="cosmic-val">الأركانا #{c["dream_arcana"]}</div><div class="cosmic-sub">{e(c["dream_arcana_desc"])}</div></div>
  </div>
  <div class="narrative-box">
    <b>دلالة المنزلة القمرية في التعبير:</b> {e(c["mansion_dream_meaning"])}<br>
    <b>توافق الطبائع:</b> {e(c["element_harmony"])}<br>
    <b>الأفق الزمني للتحقق:</b> {e(c["timing_horizon"])}
  </div>
  <h3>ثالثاً: تفكيك الرموز التراثية (ابن سيرين · النابلسي · ابن شاهين)</h3>
  <p style="line-height:1.9;color:#44403C;">{e(r["intro"])}</p>
  {rows}
  <h3>رابعاً: القراءة التركيبية المعمّقة (الذكاء الاصطناعي × الرموز × الأكاشا)</h3>
  <div class="ai-section"><div class="ai-title">1. الخلاصة التركيبية الشاملة للمشهد</div><p class="ai-body">{e(s.get("executive_synthesis", ""))}</p></div>
  <div class="ai-section"><div class="ai-title">2. الدلالة الموروثة عند أئمة التعبير</div><p class="ai-body">{e(s.get("classical_tradition_reading", ""))}</p></div>
  <div class="ai-section"><div class="ai-title">3. التوافق الكوني والتنجيم الفيدي وسجلات الأكاشا</div><p class="ai-body">{e(s.get("cosmic_and_vedic_alignment", ""))}</p></div>
  <div class="ai-section"><div class="ai-title">4. ميزان علم الحرف والجفر وتوازن العناصر الأربعة</div><p class="ai-body">{e(s.get("letter_science_and_elements", ""))}</p></div>
  <div class="ai-section"><div class="ai-title">5. البعد النفسي العميق والأنماط اللاواعية</div><p class="ai-body">{e(s.get("psychological_archetypes", ""))}</p></div>
  <div class="ai-section"><div class="ai-title">6. مسار التحقق الزمني ومؤشرات المرحلة</div><p class="ai-body">{e(s.get("manifestation_timeline", ""))}</p></div>
  <h3>خامساً: الخلاصة التنفيذية والتوصيات والآداب</h3>
  <div class="summary-box">{e(r["summary"])}</div>
  <div class="ai-section" style="margin-top:14px;"><div class="ai-title">الفرص ونقاط الانتباه</div><ul class="clean-list">{warn_opp_html}</ul></div>
  <div class="ai-section"><div class="ai-title">التوصيات الروحية والعملية المخصّصة</div><ul class="clean-list">{guidance_html}</ul></div>
  {eti}
  <div class="foot">صدر هذا التقرير عن منظومة «حِلم» بدمج أصول التعبير التراثية (ابن سيرين، النابلسي، ابن شاهين) مع خوارزميات التحليل الدلالي والذكاء الاصطناعي وحساب الجمل الكبير والمنازل القمرية والرصد الفيدي.<br>التعبير اجتهاد وظن غالب يختلف باختلاف حال الرائي وزمانه، والغيب لله وحده، ولا يغني عن استشارة أهل العلم الثقات. والله أعلم.</div>
</div></body></html>"""


# ═══════════════════════════════════════════════════════════════
# واجهة تبويب تفسير الأحلام المطوّرة
# ═══════════════════════════════════════════════════════════════
def dreams_tab():
    st.markdown("""
    <style>
    .dream-card{background:rgba(30,58,138,.06);border:1px solid rgba(30,58,138,.25);border-radius:12px;padding:14px 18px;margin:8px 0;direction:rtl;text-align:right}
    </style>""", unsafe_allow_html=True)
    st.header("🌙 مُفسِّر الأحلام الكوني الذكي")
    st.caption("تفسير موسّع يدمج الذكاء الاصطناعي مع أصول التعبير التراثية وعلم الحرف والمنازل القمرية والرصد الفيدي.")

    c1, c2, c3 = st.columns([2, 1, 2])
    name = c1.text_input("👤 الاسم", key="d_name", placeholder="اكتب اسمك")
    gender = c2.radio("⚧ الجنس", ["ذكر", "أنثى"], horizontal=True, key="d_gender")
    status = c3.selectbox("💍 الحالة الاجتماعية (اختياري)", STATUS_OPTIONS, key="d_status")

    with st.expander("🌌 ربط الرؤيا بخريطتك الشخصية وتوقيت المنام (يعزّز الدقة الكونية)"):
        rc1, rc2 = st.columns(2)
        today_dt = date.today()
        y_col, m_col = rc1.columns(2)
        year_list = list(range(today_dt.year - 20, today_dt.year + 2))
        dream_year = y_col.selectbox("سنة المنام:", year_list, index=year_list.index(today_dt.year), key="d_dream_year")
        dream_month = m_col.selectbox("شهر المنام:", list(range(1, 13)), index=today_dt.month - 1, key="d_dream_month")
        dream_date_ym = f"{dream_year:04d}-{dream_month:02d}"
        time_labels = [w[1] for w in DREAM_TIME_WINDOWS]
        time_choice = rc2.selectbox("وقت المنام:", time_labels, index=0, key="d_dream_time")
        dream_time_id = next((w[0] for w in DREAM_TIME_WINDOWS if w[1] == time_choice), "sahar")

        rc3, rc4 = st.columns(2)
        mother_name = rc3.text_input("اسم الأم (اختياري — لحساب الجفر):", key="d_mother_opt", placeholder="اختياري")
        link_birth = rc4.checkbox("ربط تاريخ الميلاد بمصفوفة القدر للرؤيا", value=False, key="d_link_birth")
        birth_date_str = ""
        if link_birth:
            b_val = st.date_input("تاريخ ميلاد الرائي:", value=date(1995, 1, 1), min_value=date(1940, 1, 1), key="d_birth_opt")
            birth_date_str = b_val.strftime("%Y-%m-%d")

    cat = st.selectbox("🔮 مجال الحلم", list(DB.keys()), key="d_cat")
    st.caption(f"عدد الرموز المتاحة في هذا المجال: {len(DB[cat]['items'])}")
    symbols = st.multiselect("✨ اختر ما رأيته في منامك (يمكن اختيار أكثر من عنصر)",
                             list(DB[cat]["items"].keys()), key=f"d_sym_{cat}")

    with st.expander("🔎 رمزي غير موجود في القائمة؟ ابحث في كل المجالات"):
        q = st.text_input("اكتب كلمة (مثال: رجوع، ذهب، طفل، مطر)", key="d_query")
        found = search_symbols(q) if q else []
        label_of = {f"{c.split(' ', 1)[-1]} › {s}": (c, s) for c, s in found}
        extra_labels = st.multiselect("نتائج البحث (اختر ما ينطبق)", list(label_of.keys()), key="d_extra")
        if q and not found:
            st.info("لم يُعثر على رمز مطابق، جرّب كلمة بحث أخرى.")

    if st.button("🔍 تحليل وتفسير الحلم الشامل", key="d_go", use_container_width=True):
        pairs = [(cat, s) for s in symbols]
        for lb in extra_labels:
            p = label_of.get(lb)
            if p and p not in pairs:
                pairs.append(p)
        if not name.strip():
            st.warning("فضلاً اكتب اسمك أولاً.")
        elif not pairs:
            st.warning("اختر رمزاً واحداً على الأقل لتفسير حلمك.")
        else:
            with st.spinner("جاري دمج الرموز التراثية مع البيانات الكونية والذكاء الاصطناعي..."):
                st.session_state["dream_result"] = interpret(
                    name.strip(), gender, status, cat, pairs, DEPTH_DEEP, FEEL_MIX, "",
                    dream_date_str=dream_date_ym,
                    dream_time_id=dream_time_id,
                    mother_name=mother_name.strip(),
                    birth_date_str=birth_date_str,
                    use_ai=True,
                )

    r = st.session_state.get("dream_result")
    if not r:
        return
    st.divider()
    st.subheader("📜 نتيجة التفسير الكوني والرمزي")
    st.info(f"**التصنيف: {r['class']}**\n\n{r['class_desc']}")
    st.markdown(f"<div class='dream-card'>{html.escape(r['intro'])}</div>", unsafe_allow_html=True)

    c = r["cosmic"]
    mc1, mc2, mc3 = st.columns(3)
    mc1.metric("ميزان صدق الرؤيا", f"{c['reliability_score']}%")
    mc2.metric("الجمل الكبير للرؤيا", str(c["dream_abjad_total"]))
    mc3.metric("المنزلة القمرية", f"{c['mansion_num']}. {c['mansion_name']}")

    mc4, mc5, mc6 = st.columns(3)
    mc4.metric("الطبع الغالب", c["dominant_element"].split("(")[0].strip())
    mc5.metric("القمر الفيدي", c["vedic_moon_sign"].split("(")[0].strip())
    mc6.metric("أركانا مصفوفة القدر", f"#{c['dream_arcana']}")

    icon = {"good": "🟢", "warn": "🔴", "mix": "🟠", "neutral": "⚪"}
    if r["entries"]:
        st.markdown("**🔮 الرموز المختارة:**")
    for it in r["entries"]:
        with st.expander(f"{icon[it['tone']]} {it['symbol']}", expanded=True):
            st.write(it["meaning"])
            if it["gender"]:
                st.caption(f"ملاحظة حسب الجنس: {it['gender']}")

    s = r["synthesis"]
    st.markdown("### 🧠 القراءة التركيبية المعمّقة (AI × الرموز × الأكاشا)")
    st.write(s.get("executive_synthesis", ""))
    with st.expander("📖 الدلالة التراثية عند أئمة التعبير", expanded=False):
        st.write(s.get("classical_tradition_reading", ""))
    with st.expander("🌌 التوافق الكوني والتنجيم الفيدي وسجلات الأكاشا", expanded=False):
        st.write(s.get("cosmic_and_vedic_alignment", ""))
    with st.expander("🔤 ميزان علم الحرف والجفر وتوازن العناصر", expanded=False):
        st.write(s.get("letter_science_and_elements", ""))
    with st.expander("🪞 البعد النفسي العميق والأنماط اللاواعية", expanded=False):
        st.write(s.get("psychological_archetypes", ""))
    with st.expander("⏳ مسار التحقق الزمني", expanded=False):
        st.write(s.get("manifestation_timeline", ""))

    st.success(r["summary"])
    if r["etiquette"]:
        st.markdown("**🕊️ آداب الرؤيا:**")
        for x in r["etiquette"]:
            st.markdown(f"- {x}")

    st.markdown("### 🖨️ التقرير الموسّع القابل للطباعة")
    report = build_dream_report_html(r)
    show_html(report, 820)
    st.download_button("⬇️ تحميل التقرير المفصّل (HTML قابل للطباعة)", report.encode("utf-8"),
                       file_name=f"dream_report_{r['name']}.html", mime="text/html", key="d_dl")
    st.caption("لحفظه PDF: اضغط «طباعة التقرير المفصّل» ثم اختر «حفظ بصيغة PDF».")


# ═══════════════════════════════════════════════════════════════
# نقطة الدخول: تبويبان
# ═══════════════════════════════════════════════════════════════
def main():
    st.set_page_config(page_title="محرك الأكاشا وعلم الجفر وتفسير الأحلام", layout="centered")
    tab1, tab2 = st.tabs(["🌟 الأكاشا وعلم الجفر", "🌙 تفسير الأحلام"])
    with tab1:
        karmic_tab()
    with tab2:
        dreams_tab()


if __name__ == "__main__":
    main()
