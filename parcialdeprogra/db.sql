-- Parcial II - Programacion Computacional III
-- Base de datos: db_academica
-- Tabla: usuarios_usss019125
-- Se puede ejecutar varias veces sin errores.

CREATE DATABASE IF NOT EXISTS `db_academica`
  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;

USE `db_academica`;

CREATE TABLE IF NOT EXISTS `usuarios_usss019125` (
  `idUsuario` INT NOT NULL AUTO_INCREMENT,
  `usuario` CHAR(35) NOT NULL,
  `clave` CHAR(35) NOT NULL,
  `nombre` CHAR(85) NOT NULL,
  `direccion` CHAR(100) NOT NULL,
  `telefono` CHAR(9) NOT NULL,
  PRIMARY KEY (`idUsuario`),
  UNIQUE KEY `usuario` (`usuario`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Usuario inicial para entrar la primera vez al login
-- usuario: admin   clave: admin123
-- (la clave se guarda como MD5 de 32 caracteres, cabe en CHAR(35))
INSERT IGNORE INTO `usuarios_usss019125` (`usuario`, `clave`, `nombre`, `direccion`, `telefono`) VALUES
('admin', MD5('admin123'), 'Administrador', 'Usulutan', '0000-0000');
