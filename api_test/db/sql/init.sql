-- =========================================================
-- Mini-Order-Test 数据库初始化脚本
-- 用途：建表 + 准备基础测试数据（用户、商品）
-- 适用：MySQL 5.7+ / 8.0+
-- =========================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 用户表 (users)
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` varchar(50) NOT NULL COMMENT '用户名',
  `password` varchar(100) NOT NULL COMMENT '密码(测试环境明文)',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ----------------------------
-- 2. 商品表 (products)
-- ----------------------------
DROP TABLE IF EXISTS `products`;
CREATE TABLE `products` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '商品ID',
  `name` varchar(100) NOT NULL COMMENT '商品名称',
  `price` decimal(10,2) NOT NULL COMMENT '商品单价',
  `stock` int(11) NOT NULL DEFAULT 0 COMMENT '库存数量',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品表';

-- ----------------------------
-- 3. 订单表 (orders)
-- ----------------------------
DROP TABLE IF EXISTS `orders`;
CREATE TABLE `orders` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `order_id` varchar(50) NOT NULL COMMENT '订单业务ID',
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `product_id` int(11) NOT NULL COMMENT '商品ID',
  `quantity` int(11) NOT NULL COMMENT '购买数量',
  `amount` decimal(10,2) NOT NULL COMMENT '订单总金额',
  `status` varchar(30) NOT NULL DEFAULT 'PENDING_PAYMENT' COMMENT '订单状态(PENDING_PAYMENT, PAID, CANCELLED, FAILED)',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_order_id` (`order_id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单表';

-- ----------------------------
-- 4. 支付记录表 (payment_records)
-- ----------------------------
DROP TABLE IF EXISTS `payment_records`;
CREATE TABLE `payment_records` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `payment_id` varchar(50) NOT NULL COMMENT '支付业务ID',
  `order_id` varchar(50) NOT NULL COMMENT '关联订单业务ID',
  `amount` decimal(10,2) NOT NULL COMMENT '支付金额',
  `status` varchar(30) NOT NULL DEFAULT 'PENDING' COMMENT '支付状态(PENDING, SUCCESS, FAILED)',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_payment_id` (`payment_id`),
  KEY `idx_order_id` (`order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='支付记录表';

-- ----------------------------
-- 5. 库存日志表 (inventory_logs)
-- ----------------------------
DROP TABLE IF EXISTS `inventory_logs`;
CREATE TABLE `inventory_logs` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '自增主键',
  `order_id` varchar(50) NOT NULL COMMENT '关联订单业务ID',
  `product_id` int(11) NOT NULL COMMENT '商品ID',
  `quantity` int(11) NOT NULL COMMENT '变动数量',
  `type` varchar(20) NOT NULL COMMENT '类型(LOCK, DEDUCT, ROLLBACK)',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_order_id` (`order_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存日志表';

-- =========================================================
-- 初始化基础测试数据 (Base Data)
-- =========================================================

-- 1. 初始化用户数据
-- user01: 正常测试账号
-- user02: 参数化多用户账号
-- user03: 备用测试账号
INSERT INTO `users` (`id`, `username`, `password`) VALUES 
(1, 'user01', '123456'),
(2, 'user02', '123456'),
(3, 'user03', '123456');

-- 2. 初始化商品数据
-- 101: 正常商品，库存100
-- 102: 正常商品，库存50
-- 103: 零库存商品，专门用于测试"库存不足"异常场景
INSERT INTO `products` (`id`, `name`, `price`, `stock`) VALUES 
(101, '测试商品A', 99.00, 100),
(102, '测试商品B', 199.00, 50),
(103, '测试商品C(零库存)', 9.90, 0);

SET FOREIGN_KEY_CHECKS = 1;

-- =========================================================
-- 执行完毕！
-- 验证：可执行 SELECT * FROM users; 和 SELECT * FROM products; 查看数据
-- =========================================================