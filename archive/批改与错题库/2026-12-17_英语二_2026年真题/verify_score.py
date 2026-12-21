# -*- coding: utf-8 -*-
"""2026 年考研英语（二）全卷自动化核分与词数统计脚本"""

# 1. 官方校准版标准答案（已含 2027 考纲附录 Q30=D 校准）
# 1-10:  C B A C A D B D C A
# 11-20: B D A D C A D B C B
official_cloze = "CBACADBDCA" + "BDADCADBCB"

# 考生完形作答（page_03.png 逐题核验）:
# 1:C 2:D 3:A(划D改A) 4:B 5:A 6:D 7:B 8:D 9:D 10:A
# 11:B 12:D 13:C 14:D 15:C 16:A 17:B 18:B 19:C 20:B
user_cloze = "CDABADBDDABDCDCABBCB"

# Reading Part A (21-40)
# Text 1 (21-25): D C A A C
# Text 2 (26-30): B A C D D (官标 Q30=D)
# Text 3 (31-35): B A C D B
# Text 4 (36-40): D C C B B
official_part_a = "DCAAC" + "BACDD" + "BACDB" + "DCCBB"

# 考生阅读 Part A 作答（page_05, 07, 09, 11 逐题核验）:
user_part_a = "DCAAC" + "BACDA" + "BACDA" + "DCCBD"

# Reading Part B (41-45)
official_part_b = "EAGCD"
user_part_b = "EAGCD"

assert len(official_cloze) == 20 and len(user_cloze) == 20
assert len(official_part_a) == 20 and len(user_part_a) == 20
assert len(official_part_b) == 5 and len(user_part_b) == 5

def grade_seq(user, off, weight, start_q):
    right = 0
    wrong = []
    for i, (u, o) in enumerate(zip(user, off)):
        if u == o:
            right += 1
        else:
            wrong.append((start_q + i, u, o))
    return right, len(off) - right, right * weight, wrong

c_r, c_w, c_score, c_errs = grade_seq(user_cloze, official_cloze, 0.5, 1)
t1_r, t1_w, t1_score, t1_errs = grade_seq(user_part_a[0:5], official_part_a[0:5], 2.0, 21)
t2_r, t2_w, t2_score, t2_errs = grade_seq(user_part_a[5:10], official_part_a[5:10], 2.0, 26)
t3_r, t3_w, t3_score, t3_errs = grade_seq(user_part_a[10:15], official_part_a[10:15], 2.0, 31)
t4_r, t4_w, t4_score, t4_errs = grade_seq(user_part_a[15:20], official_part_a[15:20], 2.0, 36)
pa_r = t1_r + t2_r + t3_r + t4_r
pa_score = t1_score + t2_score + t3_score + t4_score
pb_r, pb_w, pb_score, pb_errs = grade_seq(user_part_b, official_part_b, 2.0, 41)

obj_total = c_score + pa_score + pb_score

# Subjective scores (Shanghai strict)
trans_parts = {"P1": 2.0, "P2": 4.0, "P3": 2.5, "P4": 1.5}
trans_score = sum(trans_parts.values())
assert trans_score == 10.0

q47_score = 5.5  # range 5.5-6.0 (Shanghai strict), national ~6.0-6.5
q48_parts = {"content": 3.5, "structure": 3.5, "language": 1.5, "handwriting": 1.5}
q48_score = sum(q48_parts.values())
assert q48_score == 10.0

subj_total = trans_score + q47_score + q48_score
grand_total = obj_total + subj_total

# Verify 15-year (2012-2026) objective average
hist_obj = [50.0, 53.0, 50.5, 51.5, 52.5, 55.0, 51.0, 55.5, 54.5, 52.5, 52.0, 53.5, 44.5, 51.0, obj_total]
avg_15 = sum(hist_obj) / len(hist_obj)

print("=== 2026 ENGLISH II FULL EXAM VERIFICATION ===")
print(f"Cloze (1-20):   {c_r}/20 = {c_score:.1f}/10.0 ({c_score/10*100:.1f}%) | Wrong: {c_errs}")
print(f"Text 1 (21-25): {t1_r}/5  = {t1_score:.1f}/10.0 | Wrong: {t1_errs}")
print(f"Text 2 (26-30): {t2_r}/5  = {t2_score:.1f}/10.0 | Wrong: {t2_errs}")
print(f"Text 3 (31-35): {t3_r}/5  = {t3_score:.1f}/10.0 | Wrong: {t3_errs}")
print(f"Text 4 (36-40): {t4_r}/5  = {t4_score:.1f}/10.0 | Wrong: {t4_errs}")
print(f"Part A (21-40): {pa_r}/20 = {pa_score:.1f}/40.0 ({pa_score/40*100:.2f}%)")
print(f"Part B (41-45): {pb_r}/5  = {pb_score:.1f}/10.0 ({pb_score/10*100:.1f}%) | Wrong: {pb_errs}")
print(f"==> Objective Total: {obj_total:.1f}/60.0 ({obj_total/60*100:.2f}%)")
print(f"Q46 Translation (Shanghai): {trans_score:.1f}/15.0 {trans_parts}")
print(f"Q47 Part A Writing (Shanghai): {q47_score:.1f}/10.0")
print(f"Q48 Part B Writing (Shanghai): {q48_score:.1f}/15.0 {q48_parts}")
print(f"==> Subjective Total (Shanghai): {subj_total:.1f}/40.0 ({subj_total/40*100:.2f}%)")
print(f"==> GRAND TOTAL (Shanghai Strict): {grand_total:.1f}/100.0")
print(f"==> 2012-2026 (15 sets) Objective Avg: {avg_15:.2f}/60.0 (sum={sum(hist_obj):.1f})")

def wc(s):
    return len(s.split())

# Candidate Q47
q47_p1 = "I am writing an email to tell you how I feel about the video and my wish to learn more about your travel. My main ideas are as follows."
q47_p2 = "First of all, I think that your travel in China was really wonderful and meaning, seeing you to play with diverse Chinese traditional sites, which are valuable culture. In addition, I wish to know where are your main travelling, and which is your most lovely site of all. Finally, if you communicate with me, I will show more details about the cultural stories of the site to you, and this will make everything better."
q47_p3 = "I truly hope you will tell me your interests, looking forward to your early reply."
q47_sal = "Dear Jack,"
q47_sign = "Yours sincerely, Li Ming"
print(f"\nCandidate Q47: P1={wc(q47_p1)}, P2={wc(q47_p2)}, P3={wc(q47_p3)} | Body={wc(q47_p1)+wc(q47_p2)+wc(q47_p3)}, Full={wc(q47_p1)+wc(q47_p2)+wc(q47_p3)+wc(q47_sal)+wc(q47_sign)}")

# Upgraded Q47 Version A (Minimal fix)
q47_a_body = (
    "I am writing this email to tell you how I feel about the video of your family's travel in China and my wish to learn more about your trip. "
    "First of all, I think the video is really wonderful and heartwarming, as it was great to see you and your family visit diverse traditional Chinese sites, which carry rich cultural heritage. "
    "In addition, I would love to know which cities you mainly visited and which site was your favorite. "
    "Finally, if you are interested, I can share more cultural stories behind those places with you. "
    "I truly hope you can tell me more about your trip. I look forward to your early reply."
)
print(f"Q47 Version A: Body={wc(q47_a_body)}, Full={wc(q47_a_body)+6}")

# Upgraded Q47 Version B (Band 1 high score)
q47_b_body = (
    "Thank you so much for sharing the video of your family's trip to China. I really enjoyed watching it and would love to learn more about your journey. "
    "To begin with, the video is vivid and heartwarming. Seeing your family explore traditional Chinese landmarks and taste local food truly impressed me and brought back fond memories. "
    "Furthermore, I am eager to know more details about your itinerary, such as which cities you visited, what impressed your family most, and whether you tried any unforgettable local dishes. "
    "Please feel free to share more stories and photos when you have time. I look forward to your early reply."
)
print(f"Q47 Version B: Body={wc(q47_b_body)}, Full={wc(q47_b_body)+6}")

# Candidate Q48
q48_p1 = "The chart above gives us look at a survey results about the views of children's outdoor activities. As we can see, fitting the curious hearts ranks first, accounting for 54.60%, and enhancing the obversing power ranks second, accounting for 54.50%, which are both much higher than others. The figures reflect that the children's outdoor activities have become more and more popular and important."
q48_p2 = "Several factors may explain this situation. To begin with, with the living conditions improved, modern people tend to focus on children's phyisical health. In addition, schools and communities provide better platforms, creating positive atmosphere for children to play. Taking primary students as an example, they tend to use convenience things provided by school to take part in activities."
q48_p3 = "From what has been discussed above, we can conclude that this is a positive and welcoming trand. Therefore, all sides of society should continue to provide the healthy development, giving much more useful guidance. In a long run, this will bring lasting benefits for both individuals and society."
print(f"\nCandidate Q48: P1={wc(q48_p1)}, P2={wc(q48_p2)}, P3={wc(q48_p3)} | Total={wc(q48_p1)+wc(q48_p2)+wc(q48_p3)}")

# Upgraded Q48 Version A (Minimal fix following candidate's 10-sentence template)
q48_a_body = (
    "The chart above gives us a clear look at the survey results about people's views on children's outdoor activities. "
    "As we can see, satisfying curiosity ranks first, accounting for 54.60%, closely followed by improving observation skills at 54.50%, both of which are much higher than building physical strength (37.20%) and enhancing parent-child interaction (33.20%). "
    "These figures reflect that children's outdoor activities are widely valued for children's all-round growth. "
    "Several practical factors can help explain this situation. "
    "To begin with, with their living conditions improved, modern parents tend to focus more on children's physical and mental development. "
    "In addition, schools and communities have provided better platforms, creating a positive atmosphere for children to explore nature. "
    "Taking primary students as an example, they are eager to use convenient facilities provided by schools to take part in outdoor activities. "
    "From what has been discussed above, we can conclude that this is a positive and welcome trend. "
    "Therefore, all sides of society should continue to support this healthy development and provide more useful guidance. "
    "In the long run, this will surely bring lasting benefits to both children and our society."
)
print(f"Q48 Version A: Total={wc(q48_a_body)}")

# Upgraded Q48 Version B (Band 1 high score)
q48_b_body = (
    "The bar chart above clearly illustrates the results of a survey on people's views regarding children's outdoor activities. "
    "Specifically, satisfying curiosity and enhancing observation skills lead by a wide margin, accounting for 54.60% and 54.50% respectively, whereas improving physical fitness (37.20%) and strengthening parent-child interaction (33.20%) receive comparatively lower shares. "
    "These figures indicate that the public increasingly recognizes the intellectual and physical value of outdoor experiences for children. "
    "Several key factors underlie this phenomenon. "
    "First, with living standards rising, modern parents attach greater importance to children's all-round development rather than academic grades alone. "
    "Moreover, schools and local communities have expanded outdoor spaces and organized diverse activities, encouraging children to step away from screens and explore the natural world. "
    "For instance, many primary school pupils actively engage in nature walks and weekend sports with their parents. "
    "In conclusion, this growing appreciation for outdoor activities is an encouraging trend. "
    "Families, schools, and communities should work together to create safer and richer outdoor environments for children. "
    "In the long run, such efforts will bring lasting benefits to both young generations and society as a whole."
)
print(f"Q48 Version B: Total={wc(q48_b_body)}")
