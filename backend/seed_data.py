"""
seed_data.py - Khởi tạo dữ liệu ban đầu cho hệ thống Tư Vấn Tương Lai
Chạy một lần khi deploy. Idempotent (an toàn khi chạy nhiều lần).
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from core.database import SessionLocal, create_tables
from core.security import get_password_hash
from core.config import settings
from models.user import User
from models.package import Package
from models.content import TarotCard, ZodiacSign, NumerologyMeaning
from models.system_config import SystemConfig, DEFAULT_CONFIGS
from models.token_transaction import TokenTransaction


def seed_packages(db):
    if db.query(Package).count() > 0:
        return
    packages = [
        Package(name="free",  display_name="Miễn Phí",   free_tokens=100,  price_per_100_tokens=0,     features=["tarot_1","numerology"], is_unlimited=0, sort_order=1),
        Package(name="basic", display_name="Cơ Bản",     free_tokens=500,  price_per_100_tokens=3000,  features=["tarot_1","tarot_3","numerology","astrology"], is_unlimited=0, sort_order=2),
        Package(name="pro",   display_name="Nâng Cao",   free_tokens=2000, price_per_100_tokens=2000,  features=["tarot_1","tarot_3","tarot_celtic","numerology","astrology","ai"], is_unlimited=0, sort_order=3),
        Package(name="vip",   display_name="VIP Không Giới Hạn", free_tokens=99999, price_per_100_tokens=0, features=["all"], is_unlimited=1, sort_order=4),
    ]
    db.add_all(packages)
    db.commit()
    print("✅ Seeded packages")


def seed_system_config(db):
    for cfg in DEFAULT_CONFIGS:
        exists = db.query(SystemConfig).filter(SystemConfig.key == cfg["key"]).first()
        if not exists:
            db.add(SystemConfig(**cfg))
    db.commit()
    print("✅ Seeded system_config")


def seed_admin(db):
    if db.query(User).filter(User.role == "admin").first():
        return
    admin = User(
        email=settings.admin_email,
        username=settings.admin_username,
        hashed_password=get_password_hash(settings.admin_password),
        role="admin",
        token_balance=999999,
        is_active=True,
    )
    db.add(admin)
    db.flush()
    db.add(TokenTransaction(
        user_id=admin.id, amount=999999, transaction_type="admin_grant",
        reason="Tạo tài khoản admin", balance_after=999999, payment_method="system",
    ))
    db.commit()
    print(f"✅ Seeded admin: {settings.admin_email}")


def seed_admin2(db):
    """Seed tài khoản admin thứ hai: Admin / Anh12345"""
    if db.query(User).filter(User.email == settings.admin2_email).first():
        print(f"⏭️  Admin2 đã tồn tại: {settings.admin2_email}")
        return
    admin2 = User(
        email=settings.admin2_email,
        username=settings.admin2_username,
        hashed_password=get_password_hash(settings.admin2_password),
        role="admin",
        token_balance=999999,
        is_active=True,
    )
    db.add(admin2)
    db.flush()
    db.add(TokenTransaction(
        user_id=admin2.id, amount=999999, transaction_type="admin_grant",
        reason="Tạo tài khoản admin2", balance_after=999999, payment_method="system",
    ))
    db.commit()
    print(f"✅ Seeded admin2: {settings.admin2_email} / {settings.admin2_username}")


def seed_google_user(db):
    """Seed tài khoản Google user (Phương án B — đăng nhập form thường)"""
    if db.query(User).filter(User.email == settings.google_user_email).first():
        print(f"⏭️  Google user đã tồn tại: {settings.google_user_email}")
        return
    google_user = User(
        email=settings.google_user_email,
        username=settings.google_user_username,
        hashed_password=get_password_hash(settings.google_user_password),
        role="user",
        token_balance=settings.free_tokens_on_register,
        is_active=True,
    )
    db.add(google_user)
    db.flush()
    db.add(TokenTransaction(
        user_id=google_user.id,
        amount=settings.free_tokens_on_register,
        transaction_type="register_bonus",
        reason=f"Token thưởng khi đăng ký ({settings.free_tokens_on_register} token)",
        balance_after=settings.free_tokens_on_register,
        payment_method="system",
    ))
    db.commit()
    print(f"✅ Seeded google_user: {settings.google_user_email} / {settings.google_user_username}")


def seed_tarot(db):
    if db.query(TarotCard).count() > 0:
        return

    major = [
        (0,  "Kẻ Điên",         "The Fool",          "🃏", "Khởi đầu mới, tự do, tiềm năng vô hạn, hành trình bắt đầu", "Liều lĩnh, thiếu thận trọng, bất cẩn", "Tự do, bắt đầu, tiềm năng", "Liều lĩnh, bất cẩn"),
        (1,  "Nhà Ảo Thuật",    "The Magician",      "🎩", "Ý chí, sức mạnh, kỹ năng, tập trung, biểu hiện mong muốn", "Lừa dối, thao túng, tài năng lãng phí", "Sức mạnh, kỹ năng, ý chí", "Lừa dối, thao túng"),
        (2,  "Nữ Giáo Hoàng",   "The High Priestess","🌙", "Trực giác, bí ẩn, nội tâm, kiến thức ẩn, thiền định", "Bí mật, thiếu kiên nhẫn, bỏ lỡ trực giác", "Trực giác, bí ẩn, nội tâm", "Bí mật, thiếu kiên nhẫn"),
        (3,  "Nữ Hoàng",        "The Empress",       "👑", "Phong phú, sáng tạo, tự nhiên, mẹ, sự phát triển", "Phụ thuộc, sơ xuất bản thân, tắc nghẽn sáng tạo", "Phong phú, mẹ, sáng tạo", "Phụ thuộc, tắc nghẽn"),
        (4,  "Hoàng Đế",        "The Emperor",       "🏛️", "Quyền lực, ổn định, lãnh đạo, cấu trúc, bảo vệ", "Độc đoán, cứng nhắc, thiếu linh hoạt", "Quyền lực, lãnh đạo, ổn định", "Độc đoán, cứng nhắc"),
        (5,  "Giáo Hoàng",      "The Hierophant",    "⛪", "Truyền thống, tâm linh, tín ngưỡng, hướng dẫn, giáo dục", "Giáo điều, cứng nhắc, bảo thủ thái quá", "Truyền thống, tâm linh, giáo dục", "Giáo điều, bảo thủ"),
        (6,  "Người Tình",      "The Lovers",        "💕", "Tình yêu, hài hòa, lựa chọn, liên kết, giá trị", "Mất cân bằng, thiếu hài hòa, lựa chọn sai", "Tình yêu, hài hòa, lựa chọn", "Mất cân bằng, lựa chọn sai"),
        (7,  "Cỗ Xe",           "The Chariot",       "🏆", "Chiến thắng, kiểm soát, quyết tâm, kỷ luật, thành công", "Thiếu kiểm soát, hung hăng, thua cuộc", "Chiến thắng, kiểm soát, quyết tâm", "Mất kiểm soát, hung hăng"),
        (8,  "Sức Mạnh",        "Strength",          "🦁", "Can đảm, kiên nhẫn, tự tin, làm chủ bản năng, sức mạnh nội tâm", "Yếu đuối, thiếu tự tin, sợ hãi", "Can đảm, kiên nhẫn, tự tin", "Yếu đuối, sợ hãi"),
        (9,  "Ẩn Sĩ",           "The Hermit",        "🕯️", "Tìm kiếm nội tâm, cô độc, hướng dẫn, sáng suốt, chiêm nghiệm", "Cô lập, rút lui quá mức, từ chối giúp đỡ", "Nội tâm, cô độc, sáng suốt", "Cô lập, rút lui"),
        (10, "Bánh Xe Vận Mệnh","Wheel of Fortune",  "🎡", "Vận may, chu kỳ, định mệnh, bước ngoặt cuộc đời", "Vận đen, sức cản, bất ngờ xấu", "Vận may, chu kỳ, định mệnh", "Vận đen, bất ngờ xấu"),
        (11, "Công Lý",         "Justice",           "⚖️", "Sự thật, công bằng, luật pháp, nhân quả, cân bằng", "Bất công, thiếu trách nhiệm, thiên vị", "Công bằng, sự thật, nhân quả", "Bất công, thiên vị"),
        (12, "Kẻ Treo Ngược",   "The Hanged Man",    "🙃", "Buông bỏ, hy sinh, quan điểm mới, chờ đợi, tạm dừng", "Trì hoãn, kháng cự, hy sinh vô nghĩa", "Buông bỏ, quan điểm mới, chờ đợi", "Trì hoãn, kháng cự"),
        (13, "Thần Chết",       "Death",             "💀", "Kết thúc, chuyển hóa, thay đổi, bắt đầu mới, buông bỏ", "Kháng cự thay đổi, trì trệ, sợ mất mát", "Kết thúc, chuyển hóa, thay đổi", "Kháng cự, sợ thay đổi"),
        (14, "Điều Độ",         "Temperance",        "🌈", "Cân bằng, hài hòa, kiên nhẫn, mục đích, điều độ", "Mất cân bằng, thái quá, thiếu kiên nhẫn", "Cân bằng, hài hòa, kiên nhẫn", "Mất cân bằng, thái quá"),
        (15, "Quỷ Dữ",          "The Devil",         "😈", "Ràng buộc, bản năng, ảo tưởng, nghiện ngập, bóng tối", "Giải phóng, tự do, nhận thức, độc lập", "Ràng buộc, bóng tối, bản năng", "Giải phóng, tự do"),
        (16, "Tháp Sét",        "The Tower",         "⚡", "Sụp đổ bất ngờ, hỗn loạn, mặc khải, thức tỉnh đau đớn", "Tai họa được tránh, trì hoãn sụp đổ, sợ thay đổi", "Sụp đổ, hỗn loạn, mặc khải", "Tránh thảm họa, trì hoãn"),
        (17, "Ngôi Sao",        "The Star",          "⭐", "Hy vọng, cảm hứng, bình yên, đổi mới, niềm tin", "Tuyệt vọng, mất niềm tin, bi quan", "Hy vọng, cảm hứng, đổi mới", "Tuyệt vọng, mất niềm tin"),
        (18, "Mặt Trăng",       "The Moon",          "🌕", "Ảo tưởng, sợ hãi, vô thức, nhầm lẫn, trực giác", "Bẫy, bí mật tiết lộ, sợ hãi dịu đi", "Ảo tưởng, vô thức, sợ hãi", "Bí mật lộ ra, sợ dịu đi"),
        (19, "Mặt Trời",        "The Sun",           "☀️", "Thành công, tỏa sáng, niềm vui, sinh lực, lạc quan", "Tạm thời thất bại, ảo tưởng, u ám", "Thành công, niềm vui, lạc quan", "Thất bại tạm thời, u ám"),
        (20, "Phán Xét",        "Judgement",         "📯", "Tái sinh, lời gọi nội tâm, tha thứ, phản ánh, thức tỉnh", "Nghi ngờ bản thân, không tha thứ, bỏ lỡ cơ hội", "Tái sinh, thức tỉnh, tha thứ", "Nghi ngờ, không tha thứ"),
        (21, "Thế Giới",        "The World",         "🌍", "Hoàn thành, tích hợp, toàn vẹn, thành tựu, hành trình kết thúc", "Thiếu hoàn thành, thiếu hoàn chỉnh, đường tắt", "Hoàn thành, thành tựu, toàn vẹn", "Dở dang, thiếu hoàn chỉnh"),
    ]

    cards = []
    for num, name_vi, name_en, emoji, up, rev, kw_up, kw_rev in major:
        cards.append(TarotCard(
            name_vi=name_vi, name_en=name_en, arcana_type="major",
            card_number=num, image_emoji=emoji,
            meaning_upright=up, meaning_reversed=rev,
            keywords_upright=kw_up, keywords_reversed=kw_rev,
        ))

    # Minor Arcana - simplified (4 suits × 14 cards = 56)
    suits = [
        ("wands",    "Gậy",    "🪄", "hành động, sáng tạo, đam mê"),
        ("cups",     "Cốc",    "🍷", "cảm xúc, tình yêu, trực giác"),
        ("swords",   "Gươm",   "⚔️", "trí tuệ, xung đột, sự thật"),
        ("pentacles","Đồng",   "💰", "vật chất, tiền bạc, thực tế"),
    ]
    pip_names = ["Át","Hai","Ba","Bốn","Năm","Sáu","Bảy","Tám","Chín","Mười","Thị Đồng","Hiệp Sĩ","Hoàng Hậu","Nhà Vua"]
    for suit_en, suit_vi, emoji, theme in suits:
        for i, pip in enumerate(pip_names, 1):
            cards.append(TarotCard(
                name_vi=f"{pip} {suit_vi}",
                name_en=f"{pip} of {suit_en.capitalize()}",
                arcana_type="minor",
                card_number=i,
                suit=suit_en,
                image_emoji=emoji,
                meaning_upright=f"{pip} {suit_vi}: Năng lượng {theme} thuận chiều - sức mạnh, tiến triển và thành công trong lĩnh vực {theme}.",
                meaning_reversed=f"{pip} {suit_vi} ngược: Cản trở, mất cân bằng liên quan đến {theme}. Cần xem xét lại hướng đi.",
                keywords_upright=f"{theme}, {pip.lower()}, thuận lợi",
                keywords_reversed=f"cản trở, mất cân bằng, {theme}",
            ))

    db.add_all(cards)
    db.commit()
    print(f"✅ Seeded {len(cards)} tarot cards")


def seed_zodiac(db):
    if db.query(ZodiacSign).count() > 0:
        return

    signs = [
        ("Bạch Dương","Aries",      "♈","21/3 - 19/4", "fire","Sao Hỏa",
         "Năng động, dũng cảm, nhiệt huyết, thích khám phá và dẫn đầu.",
         "Can đảm, quyết đoán, nhiệt tình, lãnh đạo tự nhiên",
         "Thiếu kiên nhẫn, bốc đồng, ích kỷ đôi khi",
         "Sư Tử, Nhân Mã","Vận may đang lên, cơ hội mới xuất hiện tuần này.",
         "Tháng này là thời điểm tốt để khởi động dự án mới.","1,9","Đỏ"),
        ("Kim Ngưu","Taurus",       "♉","20/4 - 20/5", "earth","Sao Kim",
         "Kiên nhẫn, đáng tin cậy, thực tế, yêu thích sự ổn định và xa xỉ.",
         "Kiên định, đáng tin cậy, kiên nhẫn, thực tế",
         "Bướng bỉnh, thủ cựu, sở hữu quá mức",
         "Xử Nữ, Ma Kết","Tuần này hãy tập trung vào tài chính và ổn định cuộc sống.",
         "Tháng tốt để đầu tư và xây dựng nền tảng vững chắc.","2,6","Xanh lá"),
        ("Song Tử","Gemini",        "♊","21/5 - 20/6", "air","Sao Thủy",
         "Thông minh, linh hoạt, tò mò, giao tiếp giỏi và thích đa dạng.",
         "Linh hoạt, thông minh, giao tiếp tốt, thích nghi nhanh",
         "Thiếu nhất quán, hay thay đổi, khó đoán",
         "Thiên Bình, Bảo Bình","Giao tiếp là chìa khóa thành công tuần này.",
         "Tháng của những ý tưởng mới và kết nối quan trọng.","5,7","Vàng"),
        ("Cự Giải","Cancer",        "♋","21/6 - 22/7", "water","Mặt Trăng",
         "Nhạy cảm, chăm sóc, sâu sắc cảm xúc, trọng gia đình và kỷ niệm.",
         "Cảm thông, trung thành, trực giác mạnh, chăm sóc gia đình",
         "Dễ tổn thương, bám víu quá khứ, dễ cáu kỉnh",
         "Bọ Cạp, Song Ngư","Gia đình và cảm xúc cần được chú trọng tuần này.",
         "Tháng này hãy quan tâm đến người thân nhiều hơn.","2,7","Trắng bạc"),
        ("Sư Tử","Leo",             "♌","23/7 - 22/8", "fire","Mặt Trời",
         "Tự tin, rộng lượng, sáng tạo, yêu thích sân khấu và được ngưỡng mộ.",
         "Tự tin, sáng tạo, rộng lượng, lãnh đạo bẩm sinh",
         "Kiêu ngạo, cần được khen ngợi, độc đoán",
         "Bạch Dương, Nhân Mã","Tỏa sáng và thể hiện bản thân tốt nhất tuần này.",
         "Tháng của sự công nhận và thành công trong sự nghiệp.","1,4","Vàng kim"),
        ("Xử Nữ","Virgo",           "♍","23/8 - 22/9", "earth","Sao Thủy",
         "Cẩn thận, phân tích, thực tiễn, tỉ mỉ và luôn hướng đến hoàn hảo.",
         "Phân tích giỏi, cẩn thận, tận tụy, thực tiễn",
         "Cầu toàn, hay lo lắng, phê phán quá mức",
         "Kim Ngưu, Ma Kết","Sự tỉ mỉ và cẩn thận sẽ mang lại kết quả tốt tuần này.",
         "Tháng của sức khỏe và tổ chức cuộc sống hiệu quả.","5,6","Xanh navy"),
        ("Thiên Bình","Libra",      "♎","23/9 - 22/10","air","Sao Kim",
         "Công bằng, lịch thiệp, yêu vẻ đẹp, thích hài hòa và cân bằng.",
         "Công bằng, quyến rũ, hợp tác tốt, yêu thẩm mỹ",
         "Hay do dự, tránh xung đột, phụ thuộc người khác",
         "Song Tử, Bảo Bình","Tìm kiếm sự cân bằng trong các mối quan hệ tuần này.",
         "Tháng tốt cho hợp tác và các mối quan hệ đối tác.","6,9","Hồng phấn"),
        ("Bọ Cạp","Scorpio",        "♏","23/10-21/11","water","Sao Diêm Vương",
         "Mãnh liệt, quyết tâm, bí ẩn, đầy đam mê và sức mạnh chuyển hóa.",
         "Quyết tâm cao, trực giác sâu sắc, trung thành, mãnh liệt",
         "Ghen tuông, bí mật, trả thù dai dẳng",
         "Cự Giải, Song Ngư","Chuyển hóa và thay đổi sâu sắc đang đến với bạn.",
         "Tháng của bí mật được hé lộ và sức mạnh tái sinh.","8,0","Đỏ đậm"),
        ("Nhân Mã","Sagittarius",   "♐","22/11-21/12","fire","Sao Mộc",
         "Lạc quan, thích phiêu lưu, triết học, yêu tự do và chân lý.",
         "Lạc quan, phóng khoáng, yêu tự do, triết học",
         "Thiếu kiên nhẫn, vô trách nhiệm, bất cẩn",
         "Bạch Dương, Sư Tử","Phiêu lưu và học hỏi sẽ mang đến may mắn tuần này.",
         "Tháng của cơ hội mở rộng và phát triển cá nhân.","3,9","Tím"),
        ("Ma Kết","Capricorn",      "♑","22/12-19/1", "earth","Sao Thổ",
         "Tham vọng, kỷ luật, thực tiễn, kiên định và hướng đến mục tiêu dài hạn.",
         "Kỷ luật, tham vọng, thực tiễn, trách nhiệm cao",
         "Bi quan, cứng nhắc, làm việc quá mức",
         "Kim Ngưu, Xử Nữ","Kiên định với mục tiêu sẽ dẫn đến thành công.",
         "Tháng của kết quả từ nỗ lực lâu dài và thành tựu sự nghiệp.","8,4","Đen"),
        ("Bảo Bình","Aquarius",     "♒","20/1 - 18/2", "air","Sao Thiên Vương",
         "Độc đáo, tiến bộ, nhân đạo, thích đổi mới và tư duy vượt thời đại.",
         "Sáng tạo độc đáo, nhân đạo, tiến bộ, độc lập",
         "Lạnh lùng, khó gần, cứng đầu theo cách riêng",
         "Song Tử, Thiên Bình","Ý tưởng đột phá sẽ giúp bạn nổi bật tuần này.",
         "Tháng của đổi mới và kết nối cộng đồng rộng lớn.","4,7","Xanh da trời"),
        ("Song Ngư","Pisces",       "♓","19/2 - 20/3", "water","Sao Hải Vương",
         "Mơ mộng, nhạy cảm, từ bi, sáng tạo và kết nối với thế giới tâm linh.",
         "Từ bi, sáng tạo, nhạy cảm, trực giác phi thường",
         "Dễ bị ảnh hưởng, tránh né thực tế, hay lo lắng",
         "Cự Giải, Bọ Cạp","Trực giác và sáng tạo là sức mạnh lớn nhất của bạn.",
         "Tháng của nghệ thuật, tâm linh và tình yêu thương sâu sắc.","3,7","Xanh biển"),
    ]

    db.add_all([ZodiacSign(
        name_vi=nv, name_en=ne, symbol=sym, date_range=dr,
        element=el, ruling_planet=rp, personality=per,
        strengths=str_, weaknesses=wk, love_compatibility=lc,
        weekly_prediction=wp, monthly_prediction=mp,
        lucky_number=ln, lucky_color=lc2,
    ) for nv,ne,sym,dr,el,rp,per,str_,wk,lc,wp,mp,ln,lc2 in signs])
    db.commit()
    print("✅ Seeded 12 zodiac signs")


def seed_numerology(db):
    if db.query(NumerologyMeaning).count() > 0:
        return

    data = [
        (1, "Người lãnh đạo", False,
         "Số 1 là số của sự khởi đầu, lãnh đạo và độc lập. Bạn sinh ra để mở đường và tiên phong.",
         "Người số 1 có khả năng biểu đạt bản thân mạnh mẽ, tự lập và sáng tạo trong sự nghiệp.",
         "Linh hồn bạn khao khát tự do, độc lập và được công nhận cá nhân.",
         "Tự tin, quyết đoán, sáng tạo, tiên phong", "Ích kỷ, cứng đầu, thống trị",
         "Lãnh đạo, kinh doanh, sáng tạo tự do, khởi nghiệp",
         "Độc lập, cần không gian riêng; khi yêu hãy cho đối phương tự do"),
        (2, "Người hòa giải", False,
         "Số 2 là số của sự hợp tác, ngoại giao và nhạy cảm. Bạn giỏi kết nối người với người.",
         "Khéo léo, hợp tác, thiên về vai trò hỗ trợ và cố vấn hơn là lãnh đạo.",
         "Tâm hồn bạn khao khát tình yêu, hòa bình và sự hòa hợp.",
         "Nhạy cảm, kiên nhẫn, hợp tác, đồng cảm", "Thiếu quyết đoán, phụ thuộc, nhút nhát",
         "Thư ký, cố vấn, ngoại giao, tư vấn, nghệ thuật",
         "Trung thành và yêu sâu sắc; cần cảm giác an toàn trong tình yêu"),
        (3, "Người sáng tạo", False,
         "Số 3 là số của biểu đạt sáng tạo, giao tiếp và niềm vui. Bạn có tài năng nghệ thuật tự nhiên.",
         "Biểu đạt xuất sắc qua nghệ thuật, viết lách hoặc giao tiếp. Nhân cá tính hấp dẫn.",
         "Tâm hồn bạn muốn được biểu đạt, vui vẻ và truyền cảm hứng cho người khác.",
         "Sáng tạo, vui vẻ, giao tiếp tốt, truyền cảm hứng", "Thiếu tập trung, hay nói, phung phí",
         "Nghệ thuật, viết lách, diễn xuất, marketing, giáo dục",
         "Lãng mạn, vui vẻ trong tình yêu; tránh sự ghen tuông và độc quyền"),
        (4, "Người xây dựng", False,
         "Số 4 là số của nền tảng, kỷ luật và thực tiễn. Bạn là người xây dựng vững chắc.",
         "Đáng tin cậy, làm việc chăm chỉ, tổ chức tốt. Giỏi biến kế hoạch thành hiện thực.",
         "Tâm hồn bạn tìm kiếm sự ổn định, trật tự và thành tựu lâu dài.",
         "Đáng tin cậy, kỷ luật, thực tiễn, kiên định", "Cứng nhắc, bảo thủ, hay lo lắng",
         "Kỹ sư, kế toán, quản lý, xây dựng, tài chính",
         "Chung thủy, cần cam kết; tránh sự ép buộc và kiểm soát đối phương"),
        (5, "Người phiêu lưu", False,
         "Số 5 là số của tự do, thay đổi và phiêu lưu. Bạn yêu sự đa dạng và trải nghiệm mới.",
         "Linh hoạt, thích nghi nhanh, có khả năng thuyết phục và giao tiếp đa văn hóa.",
         "Tâm hồn bạn khao khát tự do, trải nghiệm đa dạng và không bị ràng buộc.",
         "Linh hoạt, tự do, năng động, thuyết phục", "Thiếu cam kết, bất ổn, không kiên nhẫn",
         "Bán hàng, du lịch, báo chí, quảng cáo, truyền thông",
         "Cần người yêu năng động; tránh nhàm chán và thích có nhiều không gian riêng"),
        (6, "Người chăm sóc", False,
         "Số 6 là số của trách nhiệm, gia đình và chữa lành. Bạn là người nuôi dưỡng tự nhiên.",
         "Tận tụy, chu đáo với gia đình và cộng đồng. Xuất sắc trong vai trò chăm sóc.",
         "Tâm hồn bạn khao khát tình yêu gia đình, hòa hợp và được cần đến.",
         "Yêu thương, trách nhiệm, chăm sóc, hào phóng", "Hyper-control, hy sinh bản thân, lo lắng quá mức",
         "Y tế, giáo dục, thiết kế nội thất, nhà hàng, dịch vụ xã hội",
         "Tận tâm trong tình yêu; cần được trân trọng và không nên quên bản thân"),
        (7, "Người tìm kiếm", False,
         "Số 7 là số của trí tuệ, tâm linh và sự suy ngẫm. Bạn là người phân tích và tìm kiếm chân lý.",
         "Trí tuệ sâu sắc, khả năng nghiên cứu và phân tích vượt trội. Có tố chất tâm linh.",
         "Tâm hồn bạn tìm kiếm sự thật, kiến thức và ý nghĩa sâu xa của cuộc sống.",
         "Phân tích, trực giác, tâm linh, sâu sắc", "Cô lập, hoài nghi, khó mở lòng",
         "Nghiên cứu, triết học, khoa học, tâm linh, công nghệ",
         "Cần kết nối tâm hồn sâu sắc; tránh đóng cửa cảm xúc với đối phương"),
        (8, "Người quyền năng", False,
         "Số 8 là số của quyền lực, thành công vật chất và lãnh đạo kinh doanh.",
         "Tham vọng mạnh mẽ, tư duy chiến lược, giỏi quản lý tiền bạc và nhân sự.",
         "Tâm hồn bạn khao khát thành tựu, quyền lực và để lại dấu ấn trên thế giới.",
         "Tham vọng, lãnh đạo, thực tiễn, quyết đoán", "Quyền lực quá mức, vật chất, thiếu cân bằng",
         "Kinh doanh, tài chính, bất động sản, chính trị, quản lý cấp cao",
         "Mạnh mẽ trong tình yêu; cần cân bằng giữa sự nghiệp và tình cảm"),
        (9, "Người nhân đạo", False,
         "Số 9 là số của lòng nhân từ, hoàn thành và phục vụ nhân loại.",
         "Tầm nhìn rộng, quan tâm đến cộng đồng, có tài năng nghệ thuật và lãnh đạo tinh thần.",
         "Tâm hồn bạn muốn cống hiến, chữa lành và làm cho thế giới tốt đẹp hơn.",
         "Nhân từ, lý tưởng, sáng tạo, vị tha", "Quá lý tưởng, khó buông bỏ, hay mang vác của người",
         "Nghệ thuật, từ thiện, y tế, giáo dục, hoạt động xã hội",
         "Tình yêu vô điều kiện; học cách nhận lại không chỉ cho đi"),
        (11, "Nhà tiên tri", True,
         "11 là số chủ đạo của trực giác, tâm linh và sứ mệnh truyền cảm hứng cho đại chúng.",
         "Khả năng trực giác phi thường, có sứ mệnh dẫn dắt và truyền cảm hứng. Số của nhà lãnh đạo tâm linh.",
         "Tâm hồn được sinh ra để giác ngộ và khai sáng người khác.",
         "Trực giác cao, truyền cảm hứng, tâm linh, nhạy cảm cao độ", "Lo âu, áp lực, thiếu thực tế",
         "Tâm linh, nghệ thuật, trị liệu, lãnh đạo tinh thần, nghiên cứu ngoại cảm",
         "Kết nối tâm hồn là điều thiết yếu; cần người hiểu chiều sâu nội tâm"),
        (22, "Kiến trúc sư vũ trụ", True,
         "22 là số chủ đạo mạnh nhất - người xây dựng những điều vĩ đại để lại cho nhân loại.",
         "Kết hợp tầm nhìn lớn (số 11) với khả năng thực thi thực tiễn (số 4). Tiềm năng vô hạn.",
         "Tâm hồn bạn đến để xây dựng những điều bền vững và có ý nghĩa cho nhiều người.",
         "Tầm nhìn vĩ đại, tổ chức tài ba, kiên định, thực tiễn", "Áp lực, cầu toàn quá mức, sợ thất bại",
         "Kiến trúc, kỹ thuật tầm cỡ quốc tế, chính trị, xây dựng tổ chức",
         "Tình yêu cần nền tảng vững chắc; chia sẻ tầm nhìn với đối phương"),
        (33, "Thầy giáo vũ trụ", True,
         "33 là số hiếm nhất - người thầy của nhân loại, kết hợp trực giác 11 và thực tiễn 22.",
         "Sứ mệnh chữa lành và dạy dỗ nhân loại. Loại người từ bi nhất trong thần số học.",
         "Tâm hồn bạn đến để yêu thương và chữa lành không điều kiện.",
         "Từ bi sâu sắc, chữa lành, giảng dạy, truyền cảm hứng tâm linh", "Hy sinh bản thân, gánh nặng quá lớn, kiệt sức",
         "Giảng dạy, y tế, tâm lý trị liệu, tôn giáo, nghệ thuật chữa lành",
         "Tình yêu vô điều kiện là bản chất; hãy nhớ yêu bản thân trước"),
    ]

    db.add_all([NumerologyMeaning(
        number=num, name=name, is_master_number=master,
        life_path_meaning=lp, expression_meaning=ex, soul_meaning=soul,
        strengths=str_, challenges=ch, career_advice=ca, love_advice=la,
    ) for num,name,master,lp,ex,soul,str_,ch,ca,la in data])
    db.commit()
    print("✅ Seeded numerology meanings (1-9, 11, 22, 33)")


def main():
    print("🚀 Starting seed data...")
    create_tables()
    db = SessionLocal()
    try:
        seed_packages(db)
        seed_system_config(db)
        seed_admin(db)
        seed_admin2(db)
        seed_google_user(db)
        seed_tarot(db)
        seed_zodiac(db)
        seed_numerology(db)
        print("🎉 Seed data hoàn tất!")
    except Exception as e:
        db.rollback()
        print(f"❌ Lỗi seed data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
