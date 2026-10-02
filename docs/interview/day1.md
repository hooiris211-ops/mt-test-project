# Q1：pytest 是怎么发现测试用例的？
 三个维度：
    文件名：test_*.py或者*_test.py结尾
    类名：以Test开头
    函数名：以test_*开头
我们项目里通过 pytest.ini 的 testpaths 指定了 api_test/testcases，这样即使从别的目录执行 pytest，也能稳定收集用例


# Q2：pytest 和 unittest 的核心区别？
断言方式：pytest直接用assert，unnitest用self.assertEqual
用例组织：pytest 普通函数+fixture，不用继承类，unnitest必须要继承TestCase，还要写setUp/tearDown
依赖注入：pytest通过yield做teardown，unnitest只有setup/teardown 两个固定钩子。
插件生态：pytest插件丰富，unnitest生态差一些


# Q3：pytest 的 fixture 有哪几种作用域？项目中你是怎么选的？
session，module，class，function
session， 读取环境配置，保持用户登录
module/class，一组测试临时用某个临时文件之类的
function，数据构建和清理，每个用例独立


# Q4：为什么你要用 fixture，而不是直接在用例里写初始化代码？
主要是做解耦，并且如果在用例里面直接写初始化代码，那一个case就要写一遍初始化，10个就要写10遍，重复的代码，所以用fixture统一管理
yield做清理，pytest用yield把setup和teardown分开，即使用例中途assert失败，teardown也会执行，避免资源泄漏


# Q5：什么是桩服务（Mock Server）？为什么测试里要用桩服务，而不是直接调用真实依赖？
桩服务就是独立运行的假服务，在被测服务的依赖服务不可用/响应特别慢的时候，用桩服务进行模拟，不仅可以串流程，保障流程通畅，还可以做服务端故障演练，在桩服务返回异常时，查看被测服务是否有对应的处理机制。
我的桩服务，用了FastApi来实现，（通过uvicorn启动桩服务），通过请求头控制响应模式，比方我的mock-mode传success返回正常响应，传timeout模拟超时，等等


# Q6：你的接口自动化框架是怎么分层的？每层职责是什么？
从下到上来说的话，分为common,api,service,testcase，mock也有单独的文件夹存放，一个stub服务就是一个module,
还有一些其他的，比如说config，data,reports,logs.  pytest.ini这个是放在根目录下，用来发现case写路径，还有标准smoke，order
给用例打标的