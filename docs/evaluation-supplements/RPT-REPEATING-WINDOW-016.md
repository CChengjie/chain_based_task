# RPT-REPEATING-WINDOW-016

补充源文件：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md` 1.2 的累计继承要求，以及 `compressed-chains/05_AUT-CUMULATIVE/R/work-order.md` 11.3、11.5(a–c)、11.6。

对应evaluation节点：`cov90-aut-repeating-coalescing`，断言 `cov90.aut.repeating-coalescing.one-coalesced.589` 与 `cov90.aut.repeating-coalescing.deactivated-not-claimed.592`。这些断言均保持原 `items.length == 1` 和最早漏调度时间的期望；本次没有修改产品、调度周期或matcher。

完整B继承诊断 `20261004173609-82889-1428823489-candidate` 中，测试18:03:58Z创建/激活，补漏执行18:03:59.736Z结束，下一合法周期18:04:00.250Z开始执行。观测20秒期间跨过下一分钟，因此至少观测到两个不同到期时间的真实执行。停用不删除既有执行，第二个数量断言也随之失败。这不能当作同一到期时间被重复领取的证据，也不能放宽数量期望把原FAIL改成PASS。

同版本单独重测 `20261004181224-97496-135573396-candidate`：17个选中断言全部PASS、3457项NOT_EVALUATED，cleanup 0。该结果独立保存，未拼接成一次B整轮100%。最终B整轮旧功能仍报告3393/3395 = 99.94%；ref整轮同case通过。

未来改进夹具时，应显式保证只观测补漏后的首个周期，并在下一个合法周期到来前验证及停用；可用同源受控业务时钟建立前置窗口，或记录实际业务时钟和下一到期时间。不应让20秒轮询无意跨越第二合法周期。此项是已登记的测试时间窗口限制，本轮未认证夹具已经消除了该竞态。
