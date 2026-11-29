# L1 分层采样清单（ADR-0005 A5 · 美国市场试点）

> 生成：scripts/build_l1_sample_frame.py --n 30 ｜ 采样框：星级×时间分层，
> 星级目标配额 neg/neu/pos = (10, 5, 15)（负向 ≥33%），
> 时间层 2021/2022/2023（试点数据止于 2023-08），层内系统抽样（确定性、无种子）。

**硬约束边界（manifest tier_caveat 同源）**：本清单来自 Amazon.com 美国市场，仅作 L1 判定链方法演练（去重→抽取→门禁→区间），**不得写入德国市场偏好结论**。

## 采样框（层级池大小 → 实采）

| 星级层 | 2021 | 2022 | 2023 | 层合计 |
|---|---|---|---|---|
| neg(1-2星) | 1028 | 535 | 122 | 10 实采 / 10 目标 |
| neu(3星) | 412 | 224 | 42 | 5 实采 / 5 目标 |
| pos(4-5星) | 2203 | 1286 | 294 | 15 实采 / 15 目标 |

## 样本清单（逐条可溯源：review_id/shard/asin/日期/星级）

| # | review_id | review_date | rating | asin | shard | verified | 摘要（前 80 字符） |
|---|---|---|---|---|---|---|---|
| 1 | 111e619f3544a7b9 | 2021-01-01 | 1.0 | B0742LVLMJ | raw_review_Subscription_Boxes | True | Not worth it Terrible value. Same skincare products/lines over and over again in |
| 2 | 0e76a69f90794097 | 2021-01-01 | 3.0 | B084L6QXWS | raw_review_Subscription_Boxes | True | Not my style I was disappointed with the contents of this box. The tie is nice.  |
| 3 | 1a5f56b0dd00dd47 | 2021-01-01 | 5.0 | B07G4ZWJB6 | raw_review_Subscription_Boxes | True | great mix of goodies the box contained a great mix of goodies for the cats and i |
| 4 | d5fbc597e30c30ad | 2021-02-25 | 5.0 | B0848M96D3 | raw_review_Subscription_Boxes | True | Surprise box Got my first box today!! Love the selections and a sucker for 🤩, I  |
| 5 | 694c4b63cfa533e3 | 2021-03-05 | 1.0 | B07KTB8PHS | raw_review_Subscription_Boxes | True | A box of random stationary at retail price. Not worth it! A few random pens and  |
| 6 | 01b006a0788a8818 | 2021-04-24 | 5.0 | B07XGNHYC2 | raw_review_Subscription_Boxes | True | Best monthly present! Odd tastes but my roommate loved them. Lot of fun to get t |
| 7 | 728637fa30409420 | 2021-05-18 | 1.0 | B07QL1JRCN | raw_review_Subscription_Boxes | True | save your money this was worse than sending a 2 yr old in the Dollar Tree blindf |
| 8 | a2c65fcadae1ca46 | 2021-05-21 | 3.0 | B07QL1JRCN | raw_review_Subscription_Boxes | True | Lipstick doesn’t last The lipstick only last through One drink. It comes off eas |
| 9 | 97583b22127e3fdc | 2021-06-26 | 5.0 | B07VGNQD8K | raw_review_Subscription_Boxes | True | Best idea yet I waited for my second box to write a review to make sure my thoug |
| 10 | b50f31435f8ecc23 | 2021-08-02 | 1.0 | B07QL1JRCN | raw_review_Subscription_Boxes | True | Waste of Money This is suppose to be a lip monthly subscription, I received one  |
| 11 | adde902192dbe5f1 | 2021-09-03 | 5.0 | B07VGNQD8K | raw_review_Subscription_Boxes | False | Great surprises each month My son gets me a Therabox subscription every year & i |
| 12 | 0d6f29db975a73b1 | 2022-01-01 | 2.0 | B07VXY755K | raw_review_Subscription_Boxes | True | Beware! Amazon sub starts with older box! Be aware, you will not receive the cur |
| 13 | 4be31ca5c356526f | 2022-01-01 | 4.0 | B09G3KTXKM | raw_review_Subscription_Boxes | True | 1st box seems alright My first customer service experience was wanting however,  |
| 14 | bd91d464acf29354 | 2022-01-03 | 3.0 | B08KWJ5DXV | raw_review_Subscription_Boxes | False | This was a bad kit I did the crochet subscription for a year and loved it!! The  |
| 15 | efb0f938847d6abc | 2022-02-25 | 5.0 | B07G584SHG | raw_review_Subscription_Boxes | True | Spot loved the box! The treat was really a hit, the tea bags are a lot of fun, a |
| 16 | 22455596aab95dc1 | 2022-04-02 | 1.0 | B07KTB8PHS | raw_review_Subscription_Boxes | True | Not worth the cost. Cancelled after two boxes.<br />Introductory box: Random pen |
| 17 | e14e84ed61da0c24 | 2022-04-27 | 5.0 | B0848HYLW9 | raw_review_Subscription_Boxes | True | Amazing! Just received the box yesterday and im very happy with it!<br />Was loo |
| 18 | b0623c75ab18bbdb | 2022-06-06 | 3.0 | B07HP1T567 | raw_review_Subscription_Boxes | True | The box was fun and engaging! I enjoyed the experience until I tried to access t |
| 19 | e3d90bf46a824e13 | 2022-07-13 | 4.0 | B09LWP8KL1 | raw_review_Subscription_Boxes | True | Great box but sadly the box and contents keep getting damaged when shipped to me |
| 20 | 749ca07c917a8ba8 | 2022-07-16 | 2.0 | B08R7JT3ZK | raw_review_Subscription_Boxes | True | I am more of a beginner than the first box I received. The idea was great but th |
| 21 | 6054a3c1f62113e1 | 2022-09-22 | 5.0 | B0B7PBQBWV | raw_review_Subscription_Boxes | True | This was a really fun and delicious subscription product! Cool idea! My friend a |
| 22 | 4f1beaf6a8a5cf5a | 2023-01-02 | 5.0 | B09LWP8KL1 | raw_review_Subscription_Boxes | True | It was decent It was a decent box, not too bad but not too great either. |
| 23 | 9b726e6da69d720a | 2023-01-04 | 2.0 | B08LVQWH8P | raw_review_Subscription_Boxes | False | Fair quality kit, poor customer service. The kit itself is of fair quality, but  |
| 24 | acf00c817c0753a5 | 2023-01-04 | 3.0 | B09T5SKDPM | raw_review_Subscription_Boxes | True | Great Product, but.... I agree with the gentleman that commented about full size |
| 25 | 335ef40f5f8f1def | 2023-02-03 | 5.0 | B07F8Y6BH9 | raw_review_Subscription_Boxes | True | Great teas but pricey Had this for a year but the price went up and the amount o |
| 26 | 0c69f9bfc3d2022d | 2023-02-16 | 1.0 | B07NBPQL3C | raw_review_Subscription_Boxes | True | Charge your account before you know what is in the box I have subscribed to this |
| 27 | f43ee3beaa5bf3c7 | 2023-02-28 | 5.0 | B07X5SVBJW | raw_review_Subscription_Boxes | True | I love the surprise The subscription box has a decent selection, the titles that |
| 28 | d0fd8d8e94516319 | 2023-03-18 | 5.0 | B09ZJ5YQ1B | raw_review_Subscription_Boxes | False | We love it My 4 year old son and I have been enjoying this and look forward to t |
| 29 | e3eeb6a71a66a0a7 | 2023-03-31 | 1.0 | B0BM57HJXV | raw_review_Subscription_Boxes | True | Box WAS OPENED NOT SEALED This is supposed to be a mystery box, but it came open |
| 30 | 043ec66feed79e33 | 2023-04-16 | 5.0 | B07MC49XCY | raw_review_Subscription_Boxes | True | Great box just expect it to be late Great box for the money just wish shipping w |

## 下一步（判定链接线）

1. 抽取层：对样本摘要跑规则立场基线（eval_stance_baseline.py 口径）或凭据到位后的 LLM 档；
2. 判定层：domain.decide 端到端（去重 → 计数 → 门禁 → Wilson 区间 → 四状态）；
3. 溯源：每条样本含 review_id/shard/asin/review_date，逐条可回原始 CSV 验证。
