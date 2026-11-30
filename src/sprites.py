#!/usr/bin/python
# -*- coding: latin-1 -*-

# Reggie Next - New Super Mario Bros. Wii Level Editor
# Milestone 5 - See license_short.txt for more details.

# sprites.py
# Contains code to render sprite images from New Super Mario Bros. Wii

################################################################
################################################################

# Imports
import math
import random

from PyQt6 import QtCore, QtGui

import data.common.sprite_images as common
import spritelib as SLib
from data import globals_

Qt = QtCore.Qt
ImageCache = SLib.ImageCache


################################################################
################################################################
# ---- Low-Level Classes ----

class SpriteImage_WoodenPlatform(SLib.SpriteImage):  # 23, 31, 50, 103, 106, 122
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False
        self.xOffset = -2 / self.scale
        self.color = 0

    @staticmethod
    def loadImages():
        # Load the two batches separately because another sprite only
        # loads the first three.
        if 'WoodenPlatformL' not in ImageCache:
            ImageCache['WoodenPlatformL'] = SLib.GetPixmap('wood_platform_left.png')
            ImageCache['WoodenPlatformM'] = SLib.GetPixmap('wood_platform_middle.png')
            ImageCache['WoodenPlatformR'] = SLib.GetPixmap('wood_platform_right.png')
        if 'StonePlatformL' not in ImageCache:
            ImageCache['StonePlatformL'] = SLib.GetPixmap('stone_platform_left.png')
            ImageCache['StonePlatformM'] = SLib.GetPixmap('stone_platform_middle.png')
            ImageCache['StonePlatformR'] = SLib.GetPixmap('stone_platform_right.png')
            ImageCache['BonePlatformL'] = SLib.GetPixmap('bone_platform_left.png')
            ImageCache['BonePlatformM'] = SLib.GetPixmap('bone_platform_middle.png')
            ImageCache['BonePlatformR'] = SLib.GetPixmap('bone_platform_right.png')


    def paint(self, painter):
        color = 'Wooden'
        if self.color == 0:
            color = 'Wooden'
        elif self.color == 1:
            color = 'Stone'
        elif self.color == 2:
            color = 'Bone'

        if self.width > 32:
            x = 25 if color == 'Bone' else 26
            painter.drawTiledPixmap(x, 0, int((self.width * self.scale) - 44), int(self.height * self.scale), ImageCache[color + 'PlatformM'])

        if self.width == 24:
            # replicate glitch effect for some platforms
            painter.drawPixmap(0, 0, ImageCache[color + 'PlatformR'])
            painter.drawPixmap(10, 0, ImageCache[color + 'PlatformL'])
        else:
            # normal rendering
            offs = 4 if color == 'Bone' else 3
            painter.drawPixmap(round((self.width - 16) * self.scale - offs), 0, ImageCache[color + 'PlatformR'])
            painter.drawPixmap(0, 0, ImageCache[color + 'PlatformL'])


class SpriteImage_DSStoneBlock(SLib.SpriteImage):  # 27, 28
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'DSBlockTopLeft' in ImageCache:
            return
        ImageCache['DSBlockTopLeft'] = SLib.GetPixmap('dsblock_topleft.png')
        ImageCache['DSBlockTop'] = SLib.GetPixmap('dsblock_top.png')
        ImageCache['DSBlockTopRight'] = SLib.GetPixmap('dsblock_topright.png')
        ImageCache['DSBlockLeft'] = SLib.GetPixmap('dsblock_left.png')
        ImageCache['DSBlockRight'] = SLib.GetPixmap('dsblock_right.png')
        ImageCache['DSBlockBottomLeft'] = SLib.GetPixmap('dsblock_bottomleft.png')
        ImageCache['DSBlockBottom'] = SLib.GetPixmap('dsblock_bottom.png')
        ImageCache['DSBlockBottomRight'] = SLib.GetPixmap('dsblock_bottomright.png')

    def dataChanged(self):
        # get size
        width = self.parent.spritedata[5] & 7
        if width == 0:
            width = 1
        byte5 = self.parent.spritedata[4]
        self.width = (16 + (width << 4))
        self.height = (16 << ((byte5 & 0x30) >> 4)) - 4

    def paint(self, painter):
        middle_width = int((self.width - 32) * self.scale)
        middle_height = int((self.height * self.scale) - 16)
        bottom_y = int((self.height * self.scale) - 8)
        right_x = int((self.width - 16) * self.scale)

        painter.drawPixmap(0, 0, ImageCache['DSBlockTopLeft'])
        painter.drawTiledPixmap(24, 0, middle_width, 8, ImageCache['DSBlockTop'])
        painter.drawPixmap(right_x, 0, ImageCache['DSBlockTopRight'])

        painter.drawTiledPixmap(0, 8, 24, middle_height, ImageCache['DSBlockLeft'])
        painter.drawTiledPixmap(right_x, 8, 24, middle_height, ImageCache['DSBlockRight'])

        painter.drawPixmap(0, bottom_y, ImageCache['DSBlockBottomLeft'])
        painter.drawTiledPixmap(24, bottom_y, middle_width, 8, ImageCache['DSBlockBottom'])
        painter.drawPixmap(right_x, bottom_y, ImageCache['DSBlockBottomRight'])


class SpriteImage_StarCoin(SLib.SpriteImage_Static):  # 32, 155, 389
    def __init__(self, parent, scale=1.5):
        super().__init__(
            parent,
            scale,
            ImageCache['StarCoin'],
            (0, 3),
        )


class SpriteImage_OldStoneBlock(SLib.SpriteImage):  # 30, 81, 82, 83, 84, 85, 86
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal))
        self.spikesL = False
        self.spikesR = False
        self.spikesT = False
        self.spikesB = False

        self.hasMovementAux = True

    @staticmethod
    def loadImages():
        if 'OldStoneTL' in ImageCache:
            return
        ImageCache['OldStoneTL'] = SLib.GetPixmap('oldstone_tl.png')
        ImageCache['OldStoneT'] = SLib.GetPixmap('oldstone_t.png')
        ImageCache['OldStoneTR'] = SLib.GetPixmap('oldstone_tr.png')
        ImageCache['OldStoneL'] = SLib.GetPixmap('oldstone_l.png')
        ImageCache['OldStoneM'] = SLib.GetPixmap('oldstone_m.png')
        ImageCache['OldStoneR'] = SLib.GetPixmap('oldstone_r.png')
        ImageCache['OldStoneBL'] = SLib.GetPixmap('oldstone_bl.png')
        ImageCache['OldStoneB'] = SLib.GetPixmap('oldstone_b.png')
        ImageCache['OldStoneBR'] = SLib.GetPixmap('oldstone_br.png')
        ImageCache['SpikeU'] = SLib.GetPixmap('spike_up.png')
        ImageCache['SpikeL'] = SLib.GetPixmap('spike_left.png')
        ImageCache['SpikeR'] = SLib.GetPixmap('spike_right.png')
        ImageCache['SpikeD'] = SLib.GetPixmap('spike_down.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        size = self.parent.spritedata[5]
        height = (size & 0xF0) >> 4
        width = size & 0xF
        height = 1 if height == 0 else height
        width = 1 if width == 0 else width

        self.width = width * 16 + 16
        self.height = height * 16 + 16

        if self.spikesL:  # left spikes
            self.xOffset = -16
            self.width += 16
        if self.spikesT:  # top spikes
            self.yOffset = -16
            self.height += 16
        if self.spikesR:  # right spikes
            self.width += 16
        if self.spikesB:  # bottom spikes
            self.height += 16

        # now set up the track
        if self.hasMovementAux:
            direction = self.parent.spritedata[2] & 3
            distance = (self.parent.spritedata[4] & 0xF0) >> 4
            if direction > 3:
                direction = 0

            if direction <= 1:  # horizontal
                self.aux[0].direction = 1
                self.aux[0].setSize(self.width + (distance * 16), self.height)
            else:  # vertical
                self.aux[0].direction = 2
                self.aux[0].setSize(self.width, self.height + (distance * 16))

            if direction == 0 or direction == 3:  # right, down
                self.aux[0].setPos(0, 0)
            elif direction == 1:  # left
                self.aux[0].setPos(-distance * 24, 0)
            elif direction == 2:  # up
                self.aux[0].setPos(0, -distance * 24)
        else:
            self.aux[0].setSize(0, 0)

    def paint(self, painter):
        blockX = 0
        blockY = 0
        width = self.width * self.scale
        height = self.height * self.scale

        if self.spikesL:  # left spikes
            painter.drawTiledPixmap(0, 0, 24, int(height), ImageCache['SpikeL'])
            blockX = 24
            width -= 24
        if self.spikesT:  # top spikes
            painter.drawTiledPixmap(0, 0, int(width), 24, ImageCache['SpikeU'])
            blockY = 24
            height -= 24
        if self.spikesR:  # right spikes
            painter.drawTiledPixmap(int(blockX + width - 24), 0, 24, int(height), ImageCache['SpikeR'])
            width -= 24
        if self.spikesB:  # bottom spikes
            painter.drawTiledPixmap(0, int(blockY + height - 24), int(width), 24, ImageCache['SpikeD'])
            height -= 24

        column2x = blockX + 24
        column3x = int(blockX + width - 24)
        row2y = blockY + 24
        row3y = int(blockY + height - 24)

        painter.drawPixmap(blockX, blockY, ImageCache['OldStoneTL'])
        painter.drawTiledPixmap(column2x, blockY, int(width - 48), 24, ImageCache['OldStoneT'])
        painter.drawPixmap(column3x, blockY, ImageCache['OldStoneTR'])

        painter.drawTiledPixmap(blockX, row2y, 24, int(height - 48), ImageCache['OldStoneL'])
        painter.drawTiledPixmap(column2x, row2y, int(width - 48), int(height - 48), ImageCache['OldStoneM'])
        painter.drawTiledPixmap(column3x, row2y, 24, int(height - 48), ImageCache['OldStoneR'])

        painter.drawPixmap(blockX, row3y, ImageCache['OldStoneBL'])
        painter.drawTiledPixmap(column2x, row3y, int(width - 48), 24, ImageCache['OldStoneB'])
        painter.drawPixmap(column3x, row3y, ImageCache['OldStoneBR'])


class SpriteImage_LiquidOrFog(SLib.SpriteImage):  # 53, 64, 138, 139, 216, 358, 374, 435
    def __init__(self, parent):
        super().__init__(parent)

        self.crest: QtGui.QPixmap | None = None
        self.mid: QtGui.QPixmap | None = None
        self.rise: QtGui.QPixmap | None = None
        self.riseCrestless: QtGui.QPixmap | None = None

        self.top = 0

        self.drawCrest = False
        self.risingHeight = 0

        self.locId = 0
        self.findZone()

    def findZone(self):
        if globals_.Area.areanum == -1:
            return

        self.zoneId = SLib.MapPositionToZoneID(globals_.Area.zones, self.parent.objx, self.parent.objy, True)

    def positionChanged(self):
        self.findZone()
        scene = self.parent.scene()
        if scene is not None:
            scene.update()

    def dataChanged(self):
        scene = self.parent.scene()
        if scene is not None:
            scene.update()

    def paintZone(self):
        return self.locId == 0 and self.zoneId != -1

    def realViewZone(self, painter, zoneRect):
        """
        Real view zone painter for liquids/fog
        """
        drawRise = self.risingHeight != 0
        drawCrest = self.drawCrest

        crest_rect = QtCore.QRectF()
        rise_rect = QtCore.QRectF()

        # Create the fill_rect (the area where the liquid or fog should be)
        fill_rect = QtCore.QRectF(zoneRect)
        fill_rect.setTop(self.top * self.scale)

        # Translate the fill_rect to be relative to the zone
        fill_rect.translate(-zoneRect.topLeft())

        if fill_rect.isEmpty():
            # the sprite is below the zone; don't draw anything
            return

        rise_img: QtGui.QPixmap | None = None

        # Determine where to put the rise image
        if drawRise:
            rise_rect = fill_rect.translated(0, -24 * self.risingHeight)

            # Determine what image to draw for the rise indicator
            rise_img = self.rise
            if not drawCrest or rise_rect.top() <= 0:
                # close enough to the top zone border
                rise_rect.setTop(0)
                rise_img = self.riseCrestless

            # Set the correct height
            rise_rect.setHeight(rise_img.height() if rise_img is not None else 0)

        # If all that fits in the zone is some of the crest, determine how much
        if drawCrest:
            crest_rect = QtCore.QRectF(fill_rect)
            crest_rect.setHeight(self.crest.height() if self.crest is not None else 0)

            # Adjust the fill rect
            fill_rect.setTop(crest_rect.bottom())

        # Draw everything
        if drawCrest:
            painter.drawTiledPixmap(crest_rect, self.crest)

        painter.drawTiledPixmap(fill_rect, self.mid)

        if drawRise:
            painter.drawTiledPixmap(rise_rect, rise_img)

    def realViewLocation(self, painter: QtGui.QPainter, location_rect: QtCore.QRectF):
        """
        Real view location painter for liquids/fog
        """
        if (
            self.paintZone()
            or globals_.Area.areanum == -1
            or self.mid is None
        ):
            return

        for zone in globals_.Area.zones:
            if zone.id == self.zoneId:
                break
        else:
            return

        # Only draw in the intersection of the location and the zone. The
        # intersection needs to be translated, because draw offsets are relative
        # to the location.
        draw_rect = location_rect & zone.mapRectToScene(zone.DrawRect)
        draw_rect.translate(QtCore.QPointF(1, 1) - location_rect.topLeft())

        if draw_rect.isEmpty():
            return

        x, y, width, height = draw_rect.getRect()
        if (x is None or y is None or width is None or height is None):
            return

        drawCrest = False
        crestHeight = 0

        if self.drawCrest and self.crest:
            crestHeight = self.crest.height()
            drawCrest = y < crestHeight

        if drawCrest and self.crest is not None:
            if (crestHeight - y) >= height:
                painter.drawTiledPixmap(draw_rect, self.crest, draw_rect.topLeft())
            else:
                draw_rect.setBottom(crestHeight)
                painter.drawTiledPixmap(draw_rect, self.crest, draw_rect.topLeft())
                draw_rect.setTop(crestHeight)
                draw_rect.setHeight(height - crestHeight + y)
                painter.drawTiledPixmap(draw_rect, self.mid)
        else:
            painter.drawTiledPixmap(draw_rect, self.mid, QtCore.QPointF(0, -location_rect.top() - crestHeight))


class SpriteImage_UnusedBlockPlatform(SLib.SpriteImage):  # 97, 107, 132, 160
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        self.size = (48, 48)
        self.isDark = False
        self.drawPlatformImage = True

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnusedPlatform', 'unused_platform.png')
        SLib.loadIfNotInImageCache('UnusedPlatformDark', 'unused_platform_dark.png')

    def paint(self, painter):
        if not self.drawPlatformImage:
            return

        pixmap = ImageCache['UnusedPlatformDark'] if self.isDark else ImageCache['UnusedPlatform']
        pixmap = pixmap.scaled(
            int(self.width * self.scale), int(self.height * self.scale),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
        )
        painter.drawPixmap(0, 0, pixmap)


class SpriteImage_Amp(SLib.SpriteImage_Static):  # 104, 108
    def __init__(self, parent, scale=1.5):
        super().__init__(
            parent,
            scale
        )

        self.dimensions = (-5 / self.scale, -5 / self.scale, 34 / self.scale, 34 / self.scale)

        ampAux = SLib.AuxiliaryImage(parent, 59, 50)
        ampAux.image = ImageCache['Amp']
        ampAux.setPos(-13, -13)
        self.aux.append(ampAux)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Amp', 'amp.png')

    def dataChanged(self):
        pass


class SpriteImage_Skewer(SLib.SpriteImage):  # 137, 140, 141, 142
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        self.HorzSpikeLength = ((36 * 16) + 41) / self.scale
        self.VertSpikeLength = ((36 * 16) + 39) / self.scale
        # (16 mid sections + an end section), accounting for image/sprite size difference
        self.dir = 'down'

    @staticmethod
    def loadImages():
        if 'SkewerM0up' not in ImageCache:
            for dir in ['up', 'down', 'left', 'right']:
                ImageCache['SkewerM0' + dir] = SLib.GetPixmap(f'skewer_{dir}_m_0.png')
                ImageCache['SkewerM1' + dir] = SLib.GetPixmap(f'skewer_{dir}_m_1.png')
                ImageCache['SkewerE0' + dir] = SLib.GetPixmap(f'skewer_{dir}_e_0.png')
                ImageCache['SkewerE1' + dir] = SLib.GetPixmap(f'skewer_{dir}_e_1.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        rawdistance = self.parent.spritedata[3] >> 4
        distance = (
            (16, 7, 14, 10, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16)
        )[rawdistance]
        distance += 1  # In order to hide one side of the track behind the image.
        speed = (self.parent.spritedata[2] >> 4) & 3

        L = 615
        W = 617  # 16 mid sections + an end section

        if speed == 3:
            self.aux[0].setSize(0, 0)
        else:
            if self.dir == 'up':
                self.aux[0].setPos(36, 24 - (distance * 24))
                self.aux[0].setSize(16, distance * 16)
            elif self.dir == 'down':
                self.aux[0].setPos(36, L - 24)
                self.aux[0].setSize(16, distance * 16)
            elif self.dir == 'left':
                self.aux[0].setPos(24 - (distance * 24), 36)
                self.aux[0].setSize(distance * 16, 16)
            else:
                self.aux[0].setPos(W - 24, 36)
                self.aux[0].setSize(distance * 16, 16)

    def paint(self, painter):
        color = self.parent.spritedata[3] & 15
        if color == 2 or color == 3 or color == 7:
            mid = ImageCache['SkewerM1' + self.dir]
            end = ImageCache['SkewerE1' + self.dir]
        else:
            mid = ImageCache['SkewerM0' + self.dir]
            end = ImageCache['SkewerE0' + self.dir]

        tiles = 16
        tilesize = 36
        endsizeV = 39
        endsizeH = 41
        widthV = 98
        widthH = 99

        if self.dir == 'up':
            painter.drawPixmap(0, 0, end)
            painter.drawTiledPixmap(0, endsizeV, widthV, tilesize * tiles, mid)
        elif self.dir == 'down':
            painter.drawTiledPixmap(0, 0, widthV, tilesize * tiles, mid)
            painter.drawPixmap(0, int((self.height * self.scale) - endsizeV), end)
        elif self.dir == 'left':
            painter.drawPixmap(0, 0, end)
            painter.drawTiledPixmap(endsizeH, 0, tilesize * tiles, widthH, mid)
        elif self.dir == 'right':
            painter.drawTiledPixmap(0, 0, tilesize * tiles, widthH, mid)
            painter.drawPixmap(int((self.width * self.scale) - endsizeH), 0, end)


class SpriteImage_ScrewMushroom(SLib.SpriteImage):  # 172, 382
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        self.hasBolt = False
        self.size = (124, 180)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Bolt', 'bolt.png')
        if 'ScrewShroomT' not in ImageCache:
            ImageCache['ScrewShroomT'] = SLib.GetPixmap('screw_shroom_top.png')
            ImageCache['ScrewShroomM'] = SLib.GetPixmap('screw_shroom_middle.png')
            ImageCache['ScrewShroomB'] = SLib.GetPixmap('screw_shroom_bottom.png')

    def dataChanged(self):
        mushroomId = self.parent.spritedata[2] >> 4 & 0xf
        posOffset = self.parent.spritedata[3]

        if posOffset == 0:
            posOffset = 8
        elif mushroomId == 0:
            posOffset += 1
        elif mushroomId > 0 and posOffset > 1:
            posOffset = 1

        self.height = 196 if self.hasBolt else 180
        self.xOffset = 2
        self.yOffset = posOffset * -16 + 16

    def paint(self, painter):
        y = 0
        if self.hasBolt:
            painter.drawPixmap(71, 0, ImageCache['Bolt'])
            y += 24
        painter.drawPixmap(0, y, ImageCache['ScrewShroomT'])
        painter.drawTiledPixmap(78, y + 96, 30, 144, ImageCache['ScrewShroomM'])
        painter.drawPixmap(78, y + 240, ImageCache['ScrewShroomB'])


class SpriteImage_Door(SLib.SpriteImage):  # 182, 259, 276, 277, 278
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        self.doorName = 'Door'
        self.doorDimensions = (0, 0, 32, 48)
        self.entranceOffset = (0, 48)

        entranceOutlineRect = SLib.AuxiliaryRectOutline(parent, 24, 24)
        entranceOutlineRect.setIsBehindSprite(False)
        self.aux.append(entranceOutlineRect)

    @staticmethod
    def loadImages():
        if 'DoorU' in ImageCache:
            return
        doors = {'Door': 'door', 'GhostDoor': 'ghost_door', 'TowerDoor': 'tower_door', 'CastleDoor': 'castle_door'}
        transform90 = QtGui.QTransform()
        transform180 = QtGui.QTransform()
        transform270 = QtGui.QTransform()
        transform90.rotate(90)
        transform180.rotate(180)
        transform270.rotate(270)

        for door, filename in doors.items():
            image = SLib.GetImage(f'{filename}.png')
            if image is None:
                continue
            ImageCache[door + 'U'] = QtGui.QPixmap.fromImage(image)
            ImageCache[door + 'R'] = QtGui.QPixmap.fromImage(image.transformed(transform90))
            ImageCache[door + 'D'] = QtGui.QPixmap.fromImage(image.transformed(transform180))
            ImageCache[door + 'L'] = QtGui.QPixmap.fromImage(image.transformed(transform270))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryRectOutline):
            return

        rotstatus = self.parent.spritedata[4]
        if rotstatus & 1 == 0:
            direction = 0
        else:
            direction = (rotstatus & 0x30) >> 4

        if direction > 3:
            direction = 0
        doorName = self.doorName
        doorSize = self.doorDimensions
        paintEntrancePos = False
        if direction == 0:
            self.image = ImageCache[doorName + 'U']
            self.dimensions = doorSize
            paintEntrancePos = True
        elif direction == 1:
            self.image = ImageCache[doorName + 'L']
            self.dimensions = (
                (doorSize[2] / 2) + doorSize[0] - doorSize[3],
                doorSize[1] + (doorSize[3] - (doorSize[2] / 2)),
                doorSize[3],
                doorSize[2],
            )
            paintEntrancePos = False
        elif direction == 2:
            self.image = ImageCache[doorName + 'D']
            self.dimensions = (
                doorSize[0],
                doorSize[1] + doorSize[3],
                doorSize[2],
                doorSize[3],
            )
            paintEntrancePos = False
        elif direction == 3:
            self.image = ImageCache[doorName + 'R']
            self.dimensions = (
                doorSize[0] + (doorSize[2] / 2),
                doorSize[1] + (doorSize[3] - (doorSize[2] / 2)),
                doorSize[3],
                doorSize[2],
            )
            paintEntrancePos = False

        self.aux[0].setSize(
            *(
                (0, 0, 0, 0),
                (24, 24) + self.entranceOffset,
            )[1 if paintEntrancePos else 0]
        )

    def paint(self, painter):
        if self.image is None:
            return

        painter.setOpacity(self.alpha)
        painter.drawPixmap(0, 0, self.image)
        painter.setOpacity(1)


class SpriteImage_GiantBubble(SLib.SpriteImage):  # 205, 226
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False
        self.parent.setZValue(24999)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal))

    @staticmethod
    def loadImages():
        if 'GiantBubble0' in ImageCache:
            return
        for shape in range(3):
            ImageCache[f'GiantBubble{shape}'] = SLib.GetPixmap(f'giant_bubble_{shape}.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        self.shape = self.parent.spritedata[4] >> 4
        direction = self.parent.spritedata[5] & 15
        distance = (self.parent.spritedata[5] & 0xF0) >> 4

        if self.shape > 3:
            self.shape = 0

        self.size = (
            (122, 137),
            (76, 170),
            (160, 81)
        )[self.shape]

        self.xOffset = -(self.width / 2) + 8
        self.yOffset = -(self.height / 2) + 8

        if distance == 0:
            self.aux[0].setSize(0, 0)
        elif direction == 1:  # horizontal
            self.aux[0].direction = 1
            self.aux[0].setSize((distance * 32) + self.width, 16)
            self.aux[0].setPos((-distance * 24), (self.height * 0.75) - 12)
        else:  # vertical
            self.aux[0].direction = 2
            self.aux[0].setSize(16, (distance * 32) + self.height)
            self.aux[0].setPos((self.width * 0.75) - 12, (-distance * 24))

    def paint(self, painter):
        painter.drawPixmap(0, 0, ImageCache[f'GiantBubble{self.shape}'])


class SpriteImage_Block(SLib.SpriteImage):  # 207, 208, 209, 221, 255, 256, 402, 403, 422, 423
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        rot_block_aux_image = SLib.AuxiliaryImage(parent, 24, 24)
        rot_block_aux_image.setPos(0, 0)
        self.aux.append(rot_block_aux_image)

        rot_item_aux_image = SLib.AuxiliaryImage(parent, 24, 24)
        rot_item_aux_image.setPos(0, 0)
        self.aux.append(rot_item_aux_image)

        self.tilenum = 1315
        self.contentsNybble = 5
        self.contentsOverride = None
        self.eightIsMushroom = False
        self.twelveIsMushroom = False
        self.rotates = False
        self.flipOverride = False
        self.transparent = False
        self.is_water_block = False

    def dataChanged(self):
        # SET CONTENTS
        # In the block_contents.png file:
        # 0 = Empty, 1 = Coin, 2 = Mushroom, 3 = Fire Flower, 4 = Propeller, 5 = Penguin Suit,
        # 6 = Mini Shroom, 7 = Star, 8 = Continuous Star, 9 = Yoshi Egg, 10 = 10 Coins,
        # 11 = 1-up, 12 = Vine, 13 = Spring, 14 = Shroom/Coin, 15 = Ice Flower, 16 = Toad, 17 = Hammer
        if not isinstance(self.aux[0], SLib.AuxiliaryImage) or not isinstance(self.aux[1], SLib.AuxiliaryImage):
            return

        if self.contentsOverride is not None:
            contents = self.contentsOverride
        else:
            contents = self.parent.spritedata[self.contentsNybble] & 0xF

        if contents == 2:  # 1 and 2 are always fire flowers
            contents = 3

        if contents == 12 and self.twelveIsMushroom:
            contents = 2  # 12 is a mushroom on some types
        if contents == 8 and self.eightIsMushroom:
            contents = 2  # same as above, but for type 8

        self.image = ImageCache[f'BlockContents{contents}']

        # SET UP ROTATION
        if self.rotates:
            transform = QtGui.QTransform()
            transform.translate(12, 12)

            angle = (self.parent.spritedata[4] & 0xF0) >> 4
            leftTilt = self.parent.spritedata[3] & 1

            angle *= 45 / 16

            if leftTilt == 0:
                transform.rotate(angle)
            else:
                transform.rotate(360 - angle)

            transform.translate(-12, -12)
            self.transform = transform

            self.aux[0].image = SLib.GetTile(self.tilenum).transformed(transform, QtCore.Qt.TransformationMode.SmoothTransformation)
            self.aux[0].setSize(self.aux[0].image.width(), self.aux[0].image.height())

            self.aux[1].image = ImageCache[f'BlockContents{contents}'].transformed(transform, QtCore.Qt.TransformationMode.SmoothTransformation)
            self.aux[1].setSize(self.aux[1].image.width(), self.aux[1].image.height())

            self.setSize((self.aux[0].image.width() / self.scale, self.aux[0].image.height() / self.scale))

        # Flip a switch override
        if self.flipOverride:
            flip = self.image.toImage().mirrored(True, True)
            self.image = self.image.fromImage(flip)

        # Sprite 433 scales the block by 1.5x
        if self.is_water_block:
            self.setOffset((-4, -4))
            self.setSize((36 / self.scale, 36 / self.scale))

    def paint(self, painter):
        if self.image is None or not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        if self.transparent:
            painter.setOpacity(0.5)
        else:
            painter.setOpacity(1.0)

        img_offs = 6 if self.is_water_block else 0
        scale = 36 if self.is_water_block else 24

        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        if self.rotates:
            self.aux[0].image = SLib.GetTile(self.tilenum).transformed(self.transform, QtCore.Qt.TransformationMode.SmoothTransformation)
            self.aux[0].setSize(self.aux[0].image.width(), self.aux[0].image.height())
        else:
            if self.tilenum < len(SLib.Tiles):
                painter.drawPixmap(0, 0, SLib.GetTile(self.tilenum).scaled(scale, scale))
            painter.drawPixmap(img_offs, img_offs, self.image)


class SpriteImage_SpecialCoin(SLib.SpriteImage_Static):  # 253, 371, 390
    def __init__(self, parent, scale=1.5):
        super().__init__(
            parent,
            scale,
            ImageCache['SpecialCoin'],
        )


class SpriteImage_Pipe(SLib.SpriteImage):  # 254, 339, 353, 377, 378, 379, 380, 450
    Top = 0
    Bottom = 1

    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

        self.parent.setZValue(24999)

        self.direction = 'U'
        self.color = 'Green'
        self.length1 = 4
        self.length2 = 4

    @staticmethod
    def loadImages():
        if 'PipeTopGreen' not in ImageCache:
            for color in ('Green', 'Red', 'Yellow', 'Blue'):
                color_l = color.lower()
                ImageCache[f'PipeTop{color}'] = SLib.GetPixmap(f'pipe_{color_l}_top.png')
                ImageCache[f'PipeMiddleV{color}'] = SLib.GetPixmap(f'pipe_{color_l}_middle.png')
                ImageCache[f'PipeBottom{color}'] = SLib.GetPixmap(f'pipe_{color_l}_bottom.png')
                ImageCache[f'PipeLeft{color}'] = SLib.GetPixmap(f'pipe_{color_l}_left.png')
                ImageCache[f'PipeMiddleH{color}'] = SLib.GetPixmap(f'pipe_{color_l}_center.png')
                ImageCache[f'PipeRight{color}'] = SLib.GetPixmap(f'pipe_{color_l}_right.png')

    def dataChanged(self):
        # sprite types:
        # 339 = Moving Pipe Facing Up
        # 353 = Moving Pipe Facing Down
        # 377 = Pipe Up
        # 378 = Pipe Down
        # 379 = Pipe Right
        # 380 = Pipe Left
        # 450 = Enterable Pipe Up

        size = max(self.length1, self.length2) * 16

        if self.direction in 'LR':  # horizontal
            self.width = size
            self.height = 32
            if self.direction == 'R':  # faces right
                self.xOffset = 0
            else:  # faces left
                self.xOffset = 16 - size
            self.yOffset = 0

        else:  # vertical
            self.width = 32
            self.height = size
            if self.direction == 'D':  # faces down
                self.yOffset = 0
            else:  # faces up
                self.yOffset = 16 - size
            self.xOffset = 0

        if self.direction == 'U':  # facing up
            self.yOffset = 16 - size
        else:  # facing down
            self.yOffset = 0

    def paint(self, painter):
        color = self.color
        ysize = self.height * self.scale

        # Assume moving pipes
        length1 = self.length1 * 24
        length2 = self.length2 * 24
        low = min(length1, length2)
        high = max(length1, length2)

        if self.direction == 'U':
            y1 = ysize - low
            y2 = ysize - high

            if length1 != length2:
                # draw semi-transparent pipe
                painter.save()
                painter.setOpacity(0.5)
                painter.drawPixmap(0, int(y2), ImageCache[f'PipeTop{color}'])
                painter.drawTiledPixmap(0, int(y2 + 24), 48, int(high - 24), ImageCache[f'PipeMiddleV{color}'])
                painter.restore()

            # draw opaque pipe
            painter.drawPixmap(0, int(y1), ImageCache[f'PipeTop{color}'])
            painter.drawTiledPixmap(0, int(y1 + 24), 48, int(low - 24), ImageCache[f'PipeMiddleV{color}'])

        elif self.direction == 'D':

            if length1 != length2:
                # draw semi-transparent pipe
                painter.save()
                painter.setOpacity(0.5)
                painter.drawTiledPixmap(0, 0, 48, int(high - 24), ImageCache[f'PipeMiddleV{color}'])
                painter.drawPixmap(0, int(high - 24), ImageCache[f'PipeBottom{color}'])
                painter.restore()

            # draw opaque pipe
            painter.drawTiledPixmap(0, 0, 48, int(low - 24), ImageCache[f'PipeMiddleV{color}'])
            painter.drawPixmap(0, int(low - 24), ImageCache[f'PipeBottom{color}'])

        elif self.direction == 'R':

            if length1 != length2:
                # draw semi-transparent pipe
                painter.save()
                painter.setOpacity(0.5)
                painter.drawPixmap(int(high), 0, ImageCache[f'PipeRight{color}'])
                painter.drawTiledPixmap(0, 0, int(high - 24), 48, ImageCache[f'PipeMiddleH{color}'])
                painter.restore()

            # draw opaque pipe
            painter.drawPixmap(int(low - 24), 0, ImageCache[f'PipeRight{color}'])
            painter.drawTiledPixmap(0, 0, int(low - 24), 48, ImageCache[f'PipeMiddleH{color}'])

        else:  # left

            if length1 != length2:
                # draw semi-transparent pipe
                painter.save()
                painter.setOpacity(0.5)
                painter.drawTiledPixmap(0, 0, int(high - 24), 48, ImageCache[f'PipeMiddleH{color}'])
                painter.drawPixmap(int(high - 24), 0, ImageCache[f'PipeLeft{color}'])
                painter.restore()

            # draw opaque pipe
            painter.drawTiledPixmap(24, 0, int(low - 24), 48, ImageCache[f'PipeMiddleH{color}'])
            painter.drawPixmap(0, 0, ImageCache[f'PipeLeft{color}'])


class SpriteImage_PipeStationary(SpriteImage_Pipe):  # 377, 378, 379, 380, 450
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.length = 4

    def dataChanged(self):
        self.color = (
            'Green', 'Red', 'Yellow', 'Blue',
        )[(self.parent.spritedata[5] >> 4) & 3]

        self.length1 = self.length
        self.length2 = self.length

        super().dataChanged()


class SpriteImage_UnusedGiantDoor(SLib.SpriteImage_Static):  # 319, 320
    def __init__(self, parent, scale=1.5):
        super().__init__(
            parent,
            scale,
            ImageCache['UnusedGiantDoor'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnusedGiantDoor', 'unused_giant_door.png')


class SpriteImage_BrownTowerBlock(SLib.SpriteImage):  # 354, 356
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        for vert in 'TMB':
            for horz in 'LMR':
                SLib.loadIfNotInImageCache(
                    f'BrownBlock{vert}{horz}',
                    f'brown_block_{vert}{horz}.png'
                )

    def dataChanged(self):
        size = self.parent.spritedata[5]
        height = size >> 4
        width = size & 0xF
        height = 1 if height == 0 else height
        width = 1 if width == 0 else width
        self.width = width * 16 + 16
        self.height = height * 16 + 16

    def paint(self, painter):
        width = int(self.width * self.scale)
        height = int(self.height * self.scale)

        column2x = 24
        column3x = width - 24
        row2y = 24
        row3y = height - 24
        mid_offset_x = 48
        mid_offset_y = 24

        if height % 48 == 24:
            mid_offset_y -= 12
        if width % 72 == 0:
            mid_offset_x -= 12
        elif width % 72 == 24:
            mid_offset_x -= 24

        painter.drawPixmap(0, 0, ImageCache['BrownBlockTL'])
        painter.drawTiledPixmap(column2x, 0, width - 48, 24, ImageCache['BrownBlockTM'])
        painter.drawPixmap(column3x, 0, ImageCache['BrownBlockTR'])

        painter.drawTiledPixmap(0, row2y, 24, height - 48, ImageCache['BrownBlockML'])
        painter.drawTiledPixmap(column3x, row2y, 24, height - 48, ImageCache['BrownBlockMR'])

        painter.drawPixmap(0, row3y, ImageCache['BrownBlockBL'])
        painter.drawTiledPixmap(column2x, row3y, width - 48, 24, ImageCache['BrownBlockBM'])
        painter.drawPixmap(column3x, row3y, ImageCache['BrownBlockBR'])

        # Needs to be drawn last because it covers parts the other tiles
        painter.drawTiledPixmap(12, 12, width - 24, height - 24, ImageCache['BrownBlockMM'], mid_offset_x, mid_offset_y)


class SpriteImage_RollingHillWithPipe(SLib.SpriteImage):  # 355, 360
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.aux.append(SLib.AuxiliaryCircleOutline(parent, 800))


class SpriteImage_LongSkewer(SLib.SpriteImage):  # 398, 400
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.parent.setZValue(24999) # to see sprites behind it easily
        self.spritebox.shown = False

        # 55 mid sections + an end section = 2021
        self.dir = 'left'

    @staticmethod
    def loadImages():
        if 'LongSkewerM0left' in ImageCache:
            return
        for dir in ['left', 'right']:
            ImageCache[f'LongSkewerM0{dir}'] = SLib.GetPixmap(f'skewer_{dir}_m_0.png')
            ImageCache[f'LongSkewerM1{dir}'] = SLib.GetPixmap(f'skewer_{dir}_m_1.png')
            ImageCache[f'LongSkewerE0{dir}'] = SLib.GetPixmap(f'skewer_{dir}_e_0.png')
            ImageCache[f'LongSkewerE1{dir}'] = SLib.GetPixmap(f'skewer_{dir}_e_1.png')

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryTrackObject)
            or not isinstance(self.aux[1], SLib.AuxiliaryImage)
        ):
            return

        color = self.parent.spritedata[3] & 15
        tiles = 55
        tilesize = 36
        endsize = 41
        width = 99

        pix = QtGui.QPixmap(2021, 99)
        pix.fill(Qt.GlobalColor.transparent)
        paint = QtGui.QPainter(pix)

        if color == 2 or color == 3 or color == 6 or color == 7:
            mid = ImageCache['LongSkewerM1' + self.dir]
            end = ImageCache['LongSkewerE1' + self.dir]
        else:
            mid = ImageCache['LongSkewerM0' + self.dir]
            end = ImageCache['LongSkewerE0' + self.dir]

        if self.dir == 'left':
            self.aux[0].setPos(-1896, 36)
            paint.drawPixmap(0, 0, end)
            paint.drawTiledPixmap(endsize, 0, tilesize * tiles, width, mid)
        elif self.dir == 'right':
            self.aux[0].setPos(171, 36)
            self.aux[1].setPos(-1829, 0)
            paint.drawTiledPixmap(0, 0, tilesize * tiles, width, mid)
            paint.drawPixmap(1980, 0, end)

        self.aux[1].image = pix
        self.aux[1].alpha = 0.9


class SpriteImage_MassiveSkewer(SLib.SpriteImage):  # 401, 404
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.parent.setZValue(24999) # to see sprites behind it easily

        self.SpikeLength = ((72 * 40) + 136) / self.scale
        # (40 mid sections + an end section), accounting for image/sprite size difference
        self.dir = 'down'

    @staticmethod
    def loadImages():
        if 'MassiveSkewerM0up' in ImageCache:
            return
        for dir in ['up', 'down']:
            ImageCache['MassiveSkewerM0'] = SLib.GetPixmap('massive_skewer_m_0.png')
            ImageCache['MassiveSkewerM1'] = SLib.GetPixmap('massive_skewer_m_1.png')
            ImageCache[f'MassiveSkewerE0{dir}'] = SLib.GetPixmap(f'massive_skewer_{dir}_e_0.png')
            ImageCache[f'MassiveSkewerE1{dir}'] = SLib.GetPixmap(f'massive_skewer_{dir}_e_1.png')

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryTrackObject)
            or not isinstance(self.aux[1], SLib.AuxiliaryRectOutline)
            or not isinstance(self.aux[2], SLib.AuxiliaryImage)
        ):
            return

        color = self.parent.spritedata[3] & 15
        tiles = 40
        tilesize = 72
        endsize = 136
        width = 248

        pix = QtGui.QPixmap(248, 3016)
        pix.fill(Qt.GlobalColor.transparent)
        paint = QtGui.QPainter(pix)

        if color == 2 or color == 3 or color == 6 or color == 7:
            mid = ImageCache['MassiveSkewerM1']
            end = ImageCache['MassiveSkewerE1' + self.dir]
        else:
            mid = ImageCache['MassiveSkewerM0']
            end = ImageCache['MassiveSkewerE0' + self.dir]

        offsX = 91
        offsY = -183 # Only used for down skewer

        if self.dir == 'up':
            self.aux[0].setPos(102 - offsX, -96)
            self.aux[1].setPos(-7  - offsX, -2592)
            self.aux[2].setPos(-10 - offsX, 0)
            paint.drawPixmap(0, 0, end)
            paint.drawTiledPixmap(0, endsize, width, tilesize * tiles, mid)
        elif self.dir == 'down':
            self.aux[0].setPos(102 - offsX, 184   + offsY)
            self.aux[1].setPos(-7  - offsX, 137   + offsY)
            self.aux[2].setPos(-10 - offsX, -2808 + offsY)
            paint.drawTiledPixmap(0, 0, width, tilesize * tiles, mid)
            paint.drawPixmap(0, 2880, end)

        paint = None
        self.aux[2].image = pix
        self.aux[2].alpha = 0.5


class SpriteImage_ToadHouseBalloon(SLib.SpriteImage_StaticMultiple):  # 411, 412
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.hasHandle = False
        self.livesNum = 0
        # self.livesnum: 0 = 1 life, 1 = 2 lives, etc (1 + value)

    @staticmethod
    def loadImages():
        if 'ToadHouseBalloon0' in ImageCache:
            return
        for handleCacheStr, handleFileStr in (('', ''), ('Handle', 'handle_')):
            for num in range(4):
                ImageCache['ToadHouseBalloon' + handleCacheStr + str(num)] = \
                    SLib.GetPixmap(f'mg_house_balloon_{handleFileStr}{num}.png')

    def dataChanged(self):
        self.image = ImageCache['ToadHouseBalloon' + ('Handle' if self.hasHandle else '') + str(self.livesNum)]
        self.xOffset = -13

        super().dataChanged()


# ---- High-Level Classes ----

class SpriteImage_MeasureJump(SLib.SpriteImage):
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        jumpAuxImage = SLib.AuxiliaryImage(parent, 312, 191)
        jumpAuxImage.image = ImageCache["JumpRun1"]
        jumpAuxImage.setPos(0, 0)
        self.aux.append(jumpAuxImage)

    @staticmethod
    def loadImages():
        if "JumpRun1" in ImageCache:
            return

        for i in range(1, 4):
            ImageCache[f'JumpRun{i}'] = SLib.GetPixmap(f'jump_run_{i}.png')
            ImageCache[f'JumpRunSpin{i}'] = SLib.GetPixmap(f'jump_run_spin_{i}.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        jumptype = self.parent.spritedata[2] & 3
        flags = (self.parent.spritedata[3] & 0xF0) >> 4
        direction = flags >> 3
        spin = (flags & 4) >> 2

        if jumptype > 2:
            jumptype = 0

        if spin:
            img = ImageCache[f'JumpRunSpin{jumptype + 1}']
        else:
            img = ImageCache[f'JumpRun{jumptype + 1}']

        if direction == 1:
            img = img.transformed(QtGui.QTransform().scale(-1, 1))

        self.aux[0].image = img
        width, height = img.width(), img.height()
        self.aux[0].setSize(width, height)

        if direction == 1:
            self.aux[0].setPos(-width, 0)
        else:
            self.aux[0].setPos(0, 0)


class SpriteImage_CharacterSpawner(SLib.SpriteImage_StaticMultiple):  # 9
    def dataChanged(self):
        direction = self.parent.spritedata[2] & 1
        character = self.parent.spritedata[5] & 3

        directionstr = 'L' if direction else 'R'

        self.image = ImageCache['Character' + str(character + 1) + directionstr]

        self.offset = (
            -(self.image.width() / 3),
            -(self.image.height() / self.scale),
        )

        super().dataChanged()


class SpriteImage_Goomba(SLib.SpriteImage_Static):  # 20
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Goomba'],
            (-1, -4),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Goomba', 'goomba.png')


class SpriteImage_ParaGoomba(SLib.SpriteImage_Static):  # 21
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ParaGoomba'],
            (1, -10),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ParaGoomba', 'para_goomba.png')


class SpriteImage_HorzMovingPlatform(SpriteImage_WoodenPlatform):  # 23
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.width = (((self.parent.spritedata[5] & 0xF) + 1) << 4) + (4 / self.scale)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, self.width, 16, SLib.AuxiliaryTrackObject.Horizontal))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        # get width and distance
        self.width = (((self.parent.spritedata[5] & 0xF) + 1) << 4) + (4 / self.scale)
        if self.width < 20:
            self.width = 32 + (4 / self.scale)

        distance = ((self.parent.spritedata[4] & 0xF) << 4) - 1

        # update the track
        self.aux[0].setSize(self.width + distance, 16)

        if (self.parent.spritedata[3] & 1) == 0:
            # platform goes right
            self.aux[0].setPos(0, 0)
        else:
            # platform goes left
            self.aux[0].setPos(-distance * self.scale, 0)

        # set color, silver is only used for a value of 1
        self.color = (self.parent.spritedata[3] >> 4) == 1

        self.aux[0].update()


class SpriteImage_BuzzyBeetle(SLib.SpriteImage_StaticMultiple):  # 24
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BuzzyBeetle', 'buzzy_beetle.png')
        SLib.loadIfNotInImageCache('BuzzyBeetleU', 'buzzy_beetle_u.png')
        SLib.loadIfNotInImageCache('BuzzyBeetleShell', 'buzzy_beetle_shell.png')
        SLib.loadIfNotInImageCache('BuzzyBeetleShellU', 'buzzy_beetle_shell_u.png')

    def dataChanged(self):

        orient = self.parent.spritedata[5] & 15
        if orient == 1:
            self.image = ImageCache['BuzzyBeetleU']
            self.yOffset = 0
        elif orient == 2:
            self.image = ImageCache['BuzzyBeetleShell']
            self.yOffset = 2
        elif orient == 3:
            self.image = ImageCache['BuzzyBeetleShellU']
            self.yOffset = 2
        else:
            self.image = ImageCache['BuzzyBeetle']
            self.yOffset = 0

        super().dataChanged()


class SpriteImage_Spiny(SLib.SpriteImage_StaticMultiple):  # 25
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Spiny', 'spiny.png')
        SLib.loadIfNotInImageCache('SpinyShell', 'spiny_shell.png')
        SLib.loadIfNotInImageCache('SpinyShellU', 'spiny_shell_u.png')
        SLib.loadIfNotInImageCache('SpinyBall', 'spiny_ball.png')

    def dataChanged(self):

        orient = self.parent.spritedata[5] & 15
        if orient == 1:
            self.image = ImageCache['SpinyBall']
            self.yOffset = 8
        elif orient == 2:
            self.image = ImageCache['SpinyShell']
            self.yOffset = 1
        elif orient == 3:
            self.image = ImageCache['SpinyShellU']
            self.yOffset = 2
        else:
            self.image = ImageCache['Spiny']
            self.yOffset = 0

        super().dataChanged()


class SpriteImage_UpsideDownSpiny(SLib.SpriteImage_Static):  # 26
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SpinyU'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpinyU', 'spiny_u.png')


class SpriteImage_DSStoneBlock_Vert(SpriteImage_DSStoneBlock):  # 27
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.aux.append(SLib.AuxiliaryTrackObject(parent, 32, 16, SLib.AuxiliaryTrackObject.Vertical))
        self.size = (32, 16)

    def dataChanged(self):
        super().dataChanged()
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        # get height and distance
        byte5 = self.parent.spritedata[4]
        distance = (byte5 & 0xF) << 4

        # update the track
        self.aux[0].setSize(self.width, distance + self.height)

        if (self.parent.spritedata[3] & 1) == 0:
            # block goes up
            self.aux[0].setPos(0, -distance * self.scale)
        else:
            # block goes down
            self.aux[0].setPos(0, 0)

        self.aux[0].update()


class SpriteImage_DSStoneBlock_Horz(SpriteImage_DSStoneBlock):  # 28
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.aux.append(SLib.AuxiliaryTrackObject(parent, 32, 16, SLib.AuxiliaryTrackObject.Horizontal))
        self.size = (32, 16)

    def dataChanged(self):
        super().dataChanged()
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        # get height and distance
        byte5 = self.parent.spritedata[4]
        distance = (byte5 & 0xF) << 4

        # update the track
        self.aux[0].setSize(distance + self.width, self.height)

        if (self.parent.spritedata[3] & 1) == 0:
            # block goes right
            self.aux[0].setPos(0, 0)
        else:
            # block goes left
            self.aux[0].setPos(-distance * self.scale, 0)

        self.aux[0].update()


class SpriteImage_OldStoneBlock_NoSpikes(SpriteImage_OldStoneBlock):  # 30
    pass


class SpriteImage_VertMovingPlatform(SpriteImage_WoodenPlatform):  # 31
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.width = (((self.parent.spritedata[5] & 0xF) + 1) << 4) + (4 / self.scale)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, self.width, 16, SLib.AuxiliaryTrackObject.Vertical))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        # get width and distance
        self.width = (((self.parent.spritedata[5] & 0xF) + 1) << 4) + (4 / self.scale)
        if self.width < 20:
            self.width = 32 + (4 / self.scale)

        distance = (self.parent.spritedata[4] & 0xF) << 4

        # update the track
        self.aux[0].setSize(self.width, distance + 16)

        if (self.parent.spritedata[3] & 1) == 0:
            # platform goes up
            self.aux[0].setPos(0, -distance * self.scale)
        else:
            # platform goes down
            self.aux[0].setPos(0, 0)

        # set color, silver is only used for a value of 1
        self.color = (self.parent.spritedata[3] >> 4) == 1

        self.aux[0].update()


class SpriteImage_StarCoinRegular(SpriteImage_StarCoin):  # 32
    pass


class SpriteImage_QSwitch(common.SpriteImage_Switch):  # 40
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.switchType = 'Q'

    def dataChanged(self):
        self.offset = (0, 0)
        super().dataChanged()


class SpriteImage_PSwitch(common.SpriteImage_Switch):  # 41
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.switchType = 'P'

    def dataChanged(self):
        self.offset = (0, 0)
        super().dataChanged()


class SpriteImage_ExcSwitch(common.SpriteImage_Switch):  # 42
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.switchType = 'E'

    def dataChanged(self):
        self.offset = (0, 0)
        super().dataChanged()


class SpriteImage_QSwitchBlock(SpriteImage_Block):  # 43
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48
        self.contentsOverride = 17

    def dataChanged(self):
        upsideDown = self.parent.spritedata[5] & 1
        midway = (self.parent.spritedata[2] >> 6) & 1
        self.flipOverride = upsideDown
        self.transparent = midway
        super().dataChanged()


class SpriteImage_PSwitchBlock(SpriteImage_Block):  # 44
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48
        self.contentsOverride = 18

    def dataChanged(self):
        upsideDown = self.parent.spritedata[5] & 1
        self.flipOverride = upsideDown
        self.transparent = (self.parent.spritedata[2] >> 6) & 1
        super().dataChanged()


class SpriteImage_ExcSwitchBlock(SpriteImage_Block):  # 45
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48
        self.contentsOverride = 19

    def dataChanged(self):
        upsideDown = self.parent.spritedata[5] & 1
        self.flipOverride = upsideDown
        self.transparent = (self.parent.spritedata[2] >> 6) & 1
        super().dataChanged()


class SpriteImage_Podoboo(SLib.SpriteImage):  # 46
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        podobooAuxImage = SLib.AuxiliaryImage(parent, 48, 48)
        podobooAuxImage.image = ImageCache['Podoboo0']
        podobooAuxImage.setPos(-6, -6)
        podobooAuxImage.hover = False
        self.aux.append(podobooAuxImage)

        self.dimensions = (-3, 5, 24, 24)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Podoboo0', 'podoboo.png')


class SpriteImage_Thwomp(SLib.SpriteImage_Static):  # 47
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Thwomp'],
            (-6, -6),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Thwomp', 'thwomp.png')


class SpriteImage_GiantThwomp(SLib.SpriteImage_Static):  # 48
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GiantThwomp'],
            (-8, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantThwomp', 'giant_thwomp.png')


class SpriteImage_UnusedSeesaw(SLib.SpriteImage):  # 49
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        rotationAreaAux = SLib.AuxiliaryRotationAreaOutline(parent, 48)
        rotationAreaAux.setPos(128, -36)
        self.aux.append(rotationAreaAux)

        self.image = ImageCache['UnusedPlatformDark']
        self.dimensions = (0, -8, 256, 16)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnusedPlatformDark', 'unused_platform_dark.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryRotationAreaOutline):
            return

        w = self.parent.spritedata[5] & 15
        if w == 0:
            self.width = 16 * 16  # 16 blocks wide
        else:
            self.width = w * 32
        self.image = ImageCache['UnusedPlatformDark'].scaled(
            int(self.width * self.scale), int(self.height * self.scale),
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
        )
        self.xOffset = (8 * 16) - (self.width / 2)

        swingArc = self.parent.spritedata[5] >> 4
        swingArcs = (
            45,
            4.5,
            9,
            18,
            65,
            80,
        )
        if swingArc <= 5:
            realSwingArc = swingArcs[swingArc]
        elif swingArc in (11, 15):
            realSwingArc = 0
        else:
            realSwingArc = 100  # infinite

        # angle starts at the right position (3 o'clock)
        # negative = clockwise, positive = counter-clockwise
        startAngle = 90 - realSwingArc
        spanAngle = realSwingArc * 2

        self.aux[0].SetAngle(startAngle, spanAngle)
        self.aux[0].setPos((self.width / self.scale) - 36, -36)
        self.aux[0].update()

    def paint(self, painter):
        if self.image is None:
            return

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_FallingPlatform(SpriteImage_WoodenPlatform):  # 50
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    def dataChanged(self):
        # get width
        raw_width = self.parent.spritedata[5] & 0xF
        slow = (self.parent.spritedata[5] >> 4) & 1

        self.width = ((raw_width + 1) << 4) + (4 / self.scale)
        if raw_width == 0:
            # override this for the "glitchy" effect caused by length=0
            self.width = 24
            self.xOffset = -4
        else:
            if slow:
                self.xOffset = 0
            else:
                self.xOffset = -16 * (raw_width >> 1) - 2 / self.scale

        # set color
        color = (self.parent.spritedata[3] >> 4) & 3
        self.height = 16 # reset so the image isn't too big after using the bone platform
        if color == 1:
            self.color = 1
        elif color == 3:
            self.color = 2
            self.height = 20
        else:
            self.color = 0


class SpriteImage_TiltingGirder(SLib.SpriteImage_Static):  # 51
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['TiltingGirder'],
            (-1 / 1.5, -28 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('TiltingGirder', 'tilting_girder.png')


class SpriteImage_UnusedRotPlatforms(SLib.SpriteImage):  # 52
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        posList = [(-60, -144), (-60, 144), (-204, 0), (84, 0)]
        for index in range(4):
            img = SLib.AuxiliaryImage(parent, 144, 24)
            img.setPos(posList[index][0], posList[index][1])
            img.image = ImageCache["UnusedRotPlatform"]
            self.aux.append(img)

    @staticmethod
    def loadImages():
        if 'UnusedRotPlatform' in ImageCache:
            return

        SLib.loadIfNotInImageCache('UnusedPlatformDark', 'unused_platform_dark.png')

        platform = ImageCache['UnusedPlatformDark'].scaled(
            144, 24,
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
        )
        img = QtGui.QPixmap(144, 24)
        img.fill(Qt.GlobalColor.transparent)
        paint = QtGui.QPainter(img)
        paint.setOpacity(0.8)
        paint.drawPixmap(0, 0, platform)
        ImageCache['UnusedRotPlatform'] = img


class SpriteImage_Quicksand(SpriteImage_LiquidOrFog):  # 53
    def __init__(self, parent):
        super().__init__(parent)

        self.crest = ImageCache['LiquidSandCrest']
        self.mid = ImageCache['LiquidSand']

        self.top = self.parent.objy + 8

    @staticmethod
    def loadImages():
        if 'LiquidSand' in ImageCache:
            return
        ImageCache['LiquidSand'] = SLib.GetPixmap('liquid_sand.png')
        ImageCache['LiquidSandCrest'] = SLib.GetPixmap('liquid_sand_crest.png')

    def dataChanged(self):
        self.locId = self.parent.spritedata[5] & 0x7F
        self.drawCrest = self.parent.spritedata[4] & 8 == 0

        if self.drawCrest:
            self.top = self.parent.objy + 8
        else:
            self.top = self.parent.objy

        super().dataChanged()

    def positionChanged(self):
        if self.drawCrest:
            self.top = self.parent.objy + 8
        else:
            self.top = self.parent.objy

        super().positionChanged()


class SpriteImage_Lakitu(SLib.SpriteImage_Static):  # 54
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Lakitu'],
            (-16, -24),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Lakitu', 'lakitu.png')


class SpriteImage_UnusedRisingSeesaw(SLib.SpriteImage_StaticMultiple):  # 55
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['UnusedPlatformDark'].scaled(
                168, 24,
                Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
            ),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnusedPlatformDark', 'unused_platform_dark.png')

    def dataChanged(self):
        midway = (self.parent.spritedata[3] >> 4) & 1
        if midway:
            self.alpha = 0.5
        else:
            self.alpha = 1.0


class SpriteImage_RisingTiltGirder(SLib.SpriteImage_StaticMultiple):  # 56
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['RisingTiltGirder'],
            (-32, -10),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RisingTiltGirder', 'rising_girder.png')

    def dataChanged(self):
        midway = self.parent.spritedata[5] & 1
        if midway:
            self.alpha = 0.5
        else:
            self.alpha = 1.0


class SpriteImage_KoopaTroopa(SLib.SpriteImage_StaticMultiple):  # 57
    @staticmethod
    def loadImages():
        if 'KoopaG' in ImageCache:
            return
        ImageCache['KoopaG'] = SLib.GetPixmap('koopa_green.png')
        ImageCache['KoopaR'] = SLib.GetPixmap('koopa_red.png')
        ImageCache['KoopaShellG'] = SLib.GetPixmap('koopa_green_shell.png')
        ImageCache['KoopaShellR'] = SLib.GetPixmap('koopa_red_shell.png')

    def dataChanged(self):
        # get properties
        props = self.parent.spritedata[5]
        shell = (props >> 4) & 1 or (self.parent.spritedata[2] >> 4) != 0
        red = props & 1

        if not shell:
            self.offset = (-7, -15)
            self.image = ImageCache['KoopaG'] if not red else ImageCache['KoopaR']
        else:
            del self.offset
            self.image = ImageCache['KoopaShellG'] if not red else ImageCache['KoopaShellR']

        super().dataChanged()


class SpriteImage_KoopaParatroopa(SLib.SpriteImage_StaticMultiple):  # 58
    def __init__(self, parent):
        super().__init__(parent, 1.5, None, (-7, -12))
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 0, 0, 0))

    @staticmethod
    def loadImages():
        if 'ParakoopaG' not in ImageCache:
            ImageCache['ParakoopaG'] = SLib.GetPixmap('parakoopa_green.png')
            ImageCache['ParakoopaR'] = SLib.GetPixmap('parakoopa_red.png')
        if 'KoopaShellG' not in ImageCache:
            ImageCache['KoopaShellG'] = SLib.GetPixmap('koopa_green_shell.png')
            ImageCache['KoopaShellR'] = SLib.GetPixmap('koopa_red_shell.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        # get properties
        color = self.parent.spritedata[5] & 1
        mode = (self.parent.spritedata[5] >> 4) & 3

        # 0: jumping
        # 3: shell
        if color == 0:
            if mode == 3:
                del self.offset
                self.image = ImageCache['KoopaShellG']
            else:
                self.offset = (-7, -12)
                self.image = ImageCache['ParakoopaG']
        else:
            if mode == 3:
                del self.offset
                self.image = ImageCache['KoopaShellR']
            else:
                self.offset = (-7, -12)
                self.image = ImageCache['ParakoopaR']

        if mode == 1 or mode == 2:
            track = self.aux[0]
            turnImmediately = self.parent.spritedata[4] & 1 == 1

            if mode == 1:
                track.direction = SLib.AuxiliaryTrackObject.Horizontal
                track.setSize(9 * 16, 16)
                if turnImmediately:
                    track.setPos(self.width / 2, self.height / 2)
                else:
                    track.setPos(-4 * 24 + self.width / 2, self.height / 2)
            else:
                track.direction = SLib.AuxiliaryTrackObject.Vertical
                track.setSize(16, 9 * 16)
                if turnImmediately:
                    track.setPos(self.width / 2, self.height / 2)
                else:
                    track.setPos(self.width / 2, -4 * 24 + self.height / 2)

        else:
            # hide the track
            self.aux[0].setSize(0, 0)

        super().dataChanged()


class SpriteImage_LineTiltGirder(SLib.SpriteImage_StaticMultiple):  # 59
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LineGirder'],
            (-13 / self.scale, -14),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LineGirder', 'line_tilt_girder.png')

    def dataChanged(self):
        midway = (self.parent.spritedata[3] >> 4) & 1
        self.alpha = 0.5 if midway else 1.0


class SpriteImage_SpikeTop(SLib.SpriteImage_StaticMultiple):  # 60
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SpikeTop00'],
            (0, -4),
        )

    @staticmethod
    def loadImages():
        if 'SpikeTop00' in ImageCache:
            return
        SpikeTop = SLib.GetImage('spiketop.png')
        if SpikeTop is None:
            return

        Transform = QtGui.QTransform()
        ImageCache['SpikeTop00'] = QtGui.QPixmap.fromImage(SpikeTop.mirrored(True, False))
        Transform.rotate(-90)
        ImageCache['SpikeTop10'] = ImageCache['SpikeTop00'].transformed(Transform)
        Transform.rotate(-90)
        ImageCache['SpikeTop20'] = ImageCache['SpikeTop00'].transformed(Transform)
        Transform.rotate(-90)
        ImageCache['SpikeTop30'] = ImageCache['SpikeTop00'].transformed(Transform)

        Transform = QtGui.QTransform()
        ImageCache['SpikeTop01'] = QtGui.QPixmap.fromImage(SpikeTop)
        Transform.rotate(-90)
        ImageCache['SpikeTop11'] = ImageCache['SpikeTop01'].transformed(Transform)
        Transform.rotate(-90)
        ImageCache['SpikeTop21'] = ImageCache['SpikeTop01'].transformed(Transform)
        Transform.rotate(-90)
        ImageCache['SpikeTop31'] = ImageCache['SpikeTop01'].transformed(Transform)

    def dataChanged(self):
        orientation = (self.parent.spritedata[5] >> 4) & 3
        direction = self.parent.spritedata[5] & 1

        self.image = ImageCache[f'SpikeTop{orientation}{direction}']

        self.offset = (
            (0, -4),
            (-4, 0),
            (0, 0),
            (0, 0),
        )[orientation]

        super().dataChanged()


class SpriteImage_BigBoo(SLib.SpriteImage):  # 61
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        bigBooAuxImage = SLib.AuxiliaryImage(parent, 243, 248)
        bigBooAuxImage.image = ImageCache['BigBoo']
        bigBooAuxImage.setPos(-48, -48)
        bigBooAuxImage.hover = False
        self.aux.append(bigBooAuxImage)

        self.dimensions = (-38, -80, 98, 102)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BigBoo', 'bigboo.png')


class SpriteImage_SpinningFirebar(SLib.SpriteImage):  # 62
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        # Get all of the fireballs
        # (This sprite supports up to 40, but only 31 are used)
        for i in range(31):
            fireball_aux = SLib.AuxiliaryImage(parent, 22, 22)
            fireball_aux.image = ImageCache['Fireball']
            fireball_aux.alpha = 0.0
            fireball_aux.setIsBehindSprite(False)
            self.aux.append(fireball_aux)

        center_fireball_aux = SLib.AuxiliaryImage(parent, 22, 22)
        center_fireball_aux.setPos(0.0, 2.0)
        center_fireball_aux.image = ImageCache['Fireball']
        center_fireball_aux.setIsBehindSprite(False)
        self.aux.append(center_fireball_aux)

        # Circle to represent the entire rotation radius
        self.aux.append(SLib.AuxiliaryCircleOutline(parent, 12, Qt.AlignmentFlag.AlignCenter))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Fireball', 'fire_ball.png')
        SLib.loadIfNotInImageCache('FirebarBase', 'firebar_base_0.png')
        SLib.loadIfNotInImageCache('FirebarBaseWide', 'firebar_base_1.png')

    def dataChanged(self):
        if not isinstance(self.aux[-1], SLib.AuxiliaryCircleOutline):
            return

        length = (self.parent.spritedata[5] & 0xF) + 1
        is_double = (self.parent.spritedata[5] >> 4) & 1
        wide_base = (self.parent.spritedata[3] >> 4) & 1

        # Set the width of the circle
        width = ((length - 0.5) * 2) * 12
        self.aux[-1].setSize(width)

        if wide_base:
            self.aux[-1].setPos(self.aux[-1].x() + 12, self.aux[-1].y())

        # Position the first fireball
        offs_x = 8 if wide_base else 0
        self.aux[-2].setPos((offs_x * self.scale) + 1, 2)

        for i in range(len(self.aux) - 2):
            self.aux[i].alpha = 0.0

        # Now handle the rest
        offs = ((12 + offs_x) * self.scale) + 1
        neg_offs = ((12 - offs_x) * self.scale) - 1

        for i in range(length - 1):
            _cos = math.cos(0.00390625)
            if i < length:
                self.aux[i].alpha = 1.0
                self.aux[i].setPos(offs * _cos, 2)
                if is_double:
                    self.aux[i + length].alpha = 1.0
                    self.aux[i + length].setPos(-(neg_offs * _cos), 2)

            offs += 12 * self.scale
            neg_offs += 12 * self.scale

        self.image = ImageCache['FirebarBase'] if not wide_base else ImageCache['FirebarBaseWide']
        self.xOffset = 0 if not wide_base else -8
        self.width = 16 if not wide_base else 32

    def paint(self, painter):
        if self.image is None:
            return

        for i in range(len(self.aux) - 1):
            self.aux[i].setVisible(globals_.RealViewEnabled)

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_SpikeBall(SLib.SpriteImage_Static):  # 63
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SpikeBall'],
            (0, 16)
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpikeBall', 'spike_ball.png')


class SpriteImage_OutdoorsFog(SpriteImage_LiquidOrFog):  # 64
    def __init__(self, parent):
        super().__init__(parent)
        self.mid = ImageCache['OutdoorsFog']
        self.top = self.parent.objy

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('OutdoorsFog', 'fog_outdoors.png')

    def dataChanged(self):
        self.locId = self.parent.spritedata[5] & 0x7F
        super().dataChanged()

    def positionChanged(self):
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_PipePiranhaUp(SLib.SpriteImage_Static):  # 65
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipePlantUp'],
            (4 / 1.5, -30),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipePlantUp', 'piranha_pipe_up.png')


class SpriteImage_PipePiranhaDown(SLib.SpriteImage_Static):  # 66
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipePlantDown'],
            (4 / 1.5, 32),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipePlantDown', 'piranha_pipe_down.png')


class SpriteImage_PipePiranhaRight(SLib.SpriteImage_Static):  # 67
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipePlantRight'],
            (32, 4 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipePlantRight', 'piranha_pipe_right.png')


class SpriteImage_PipePiranhaLeft(SLib.SpriteImage_Static):  # 68
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipePlantLeft'],
            (-30, 4 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipePlantLeft', 'piranha_pipe_left.png')


class SpriteImage_PipeFiretrapUp(SLib.SpriteImage_Static):  # 69
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipeFiretrapUp'],
            (-8 / 1.5, -26),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipeFiretrapUp', 'firetrap_pipe_up.png')


class SpriteImage_PipeFiretrapDown(SLib.SpriteImage_Static):  # 70
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipeFiretrapDown'],
            (-8 / 1.5, 32),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipeFiretrapDown', 'firetrap_pipe_down.png')


class SpriteImage_PipeFiretrapRight(SLib.SpriteImage_Static):  # 71
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipeFiretrapRight'],
            (32, 10 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipeFiretrapRight', 'firetrap_pipe_right.png')


class SpriteImage_PipeFiretrapLeft(SLib.SpriteImage_Static):  # 72
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PipeFiretrapLeft'],
            (-26, 10 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PipeFiretrapLeft', 'firetrap_pipe_left.png')


class SpriteImage_GroundPiranha(SLib.SpriteImage_StaticMultiple):  # 73
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.xOffset = -20

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GroundPiranha', 'ground_piranha.png')
        SLib.loadIfNotInImageCache('GroundPiranhaU', 'ground_piranha_ceiling.png')

    def dataChanged(self):

        upsideDown = self.parent.spritedata[5] & 1
        if not upsideDown:
            self.yOffset = 14 / self.scale
            self.image = ImageCache['GroundPiranha']
        else:
            self.yOffset = -2 / self.scale
            self.image = ImageCache['GroundPiranhaU']

        super().dataChanged()


class SpriteImage_BigGroundPiranha(SLib.SpriteImage_StaticMultiple):  # 74
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.xOffset = -64

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BigGroundPiranha', 'big_ground_piranha.png')
        SLib.loadIfNotInImageCache('BigGroundPiranhaU', 'big_ground_piranha_ceiling.png')

    def dataChanged(self):

        upsideDown = self.parent.spritedata[5] & 1
        if not upsideDown:
            self.yOffset = -46 / self.scale
            self.image = ImageCache['BigGroundPiranha']
        else:
            self.yOffset = -4 / self.scale
            self.image = ImageCache['BigGroundPiranhaU']

        super().dataChanged()


class SpriteImage_GroundFiretrap(SLib.SpriteImage_StaticMultiple):  # 75
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.xOffset = 5

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GroundFiretrap', 'ground_firetrap.png')
        SLib.loadIfNotInImageCache('GroundFiretrapU', 'ground_firetrap_ceiling.png')

    def dataChanged(self):

        upsideDown = self.parent.spritedata[5] & 1
        if not upsideDown:
            self.yOffset = -13 / self.scale
            self.image = ImageCache['GroundFiretrap']
        else:
            self.yOffset = -2 / self.scale
            self.image = ImageCache['GroundFiretrapU']

        super().dataChanged()


class SpriteImage_BigGroundFiretrap(SLib.SpriteImage_StaticMultiple):  # 76
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.xOffset = -12

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BigGroundFiretrap', 'big_ground_firetrap.png')
        SLib.loadIfNotInImageCache('BigGroundFiretrapU', 'big_ground_firetrap_ceiling.png')

    def dataChanged(self):

        upsideDown = self.parent.spritedata[5] & 1
        if not upsideDown:
            self.yOffset = -100 / self.scale
            self.image = ImageCache['BigGroundFiretrap']
        else:
            self.yOffset = -4 / self.scale
            self.image = ImageCache['BigGroundFiretrapU']

        super().dataChanged()


class SpriteImage_ShipKey(SLib.SpriteImage_Static):  # 77
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ShipKey'],
            (0, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ShipKey', 'ship_key.png')


class SpriteImage_CloudTrampoline(SLib.SpriteImage_StaticMultiple):  # 78
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['CloudTrSmall'],
            (-2, -2),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CloudTrBig', 'cloud_trampoline_big.png')
        SLib.loadIfNotInImageCache('CloudTrSmall', 'cloud_trampoline_small.png')

    def dataChanged(self):

        size = (self.parent.spritedata[4] >> 4) & 1
        if size == 0:
            self.image = ImageCache['CloudTrSmall']
        else:
            self.image = ImageCache['CloudTrBig']

        super().dataChanged()


class SpriteImage_FireBro(SLib.SpriteImage_Static):  # 80
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FireBro'],
            (-8, -22),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FireBro', 'firebro.png')


class SpriteImage_OldStoneBlock_SpikesLeft(SpriteImage_OldStoneBlock):  # 81
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spikesL = True


class SpriteImage_OldStoneBlock_SpikesRight(SpriteImage_OldStoneBlock):  # 82
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spikesR = True


class SpriteImage_OldStoneBlock_SpikesLeftRight(SpriteImage_OldStoneBlock):  # 83
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spikesL = True
        self.spikesR = True


class SpriteImage_OldStoneBlock_SpikesTop(SpriteImage_OldStoneBlock):  # 84
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spikesT = True


class SpriteImage_OldStoneBlock_SpikesBottom(SpriteImage_OldStoneBlock):  # 85
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spikesB = True


class SpriteImage_OldStoneBlock_SpikesTopBottom(SpriteImage_OldStoneBlock):  # 86
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spikesT = True
        self.spikesB = True


class SpriteImage_TrampolineWall(SLib.SpriteImage_StaticMultiple):  # 87
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnusedPlatformDark', 'unused_platform_dark.png')

    def dataChanged(self):
        height = (self.parent.spritedata[5] & 15) + 1

        self.image = ImageCache['UnusedPlatformDark'].scaled(
            24, height * 24,
            Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
        )
        self.height = height * 16

        super().dataChanged()


class SpriteImage_BulletBillLauncher(SLib.SpriteImage):  # 92
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BBLauncherT', 'bullet_launcher_top.png')
        SLib.loadIfNotInImageCache('BBLauncherM', 'bullet_launcher_middle.png')

    def dataChanged(self):
        height = (self.parent.spritedata[5] & 0xF0) >> 4

        self.height = (height + 2) * 16
        self.yOffset = (height + 1) * -16

    def paint(self, painter):
        painter.drawPixmap(0, 0, ImageCache['BBLauncherT'])
        painter.drawTiledPixmap(0, 48, 24, int(self.height * self.scale - 48), ImageCache['BBLauncherM'])


class SpriteImage_BanzaiBillLauncher(SLib.SpriteImage_Static):  # 93
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['BanzaiLauncher'],
            (-32, -67),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BanzaiLauncher', 'banzai_launcher.png')


class SpriteImage_BoomerangBro(SLib.SpriteImage_Static):  # 94
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['BoomerangBro'],
            (-8, -22),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BoomerangBro', 'boomerangbro.png')


class SpriteImage_HammerBroNormal(SLib.SpriteImage_Static):  # 95
    def __init__(self, parent, scale=1.5):
        super().__init__(
            parent,
            scale,
            ImageCache['HammerBro'],
            (-4, -21)
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('HammerBro', 'hammerbro.png')


class SpriteImage_RotationControllerSwaying(SLib.SpriteImage):  # 96
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.parent.setZValue(100000)
        self.aux.append(SLib.AuxiliaryRotationAreaOutline(parent, 48))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryRotationAreaOutline):
            return

        # get the swing arc: 4 == 90 degrees (45 left from the origin, 45 right)
        swingArc = self.parent.spritedata[2] >> 4
        realSwingArc = swingArc * 11.25

        # angle starts at the right position (3 o'clock)
        # negative = clockwise, positive = counter-clockwise
        startAngle = 90 - realSwingArc
        spanAngle = realSwingArc * 2

        self.aux[0].SetAngle(startAngle, spanAngle)
        self.aux[0].update()


class SpriteImage_RotationControlledSolidBetaPlatform(SpriteImage_UnusedBlockPlatform):  # 97
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.isDark = True

    def dataChanged(self):
        width = (self.parent.spritedata[3] & 1) << 4 | (self.parent.spritedata[4] >> 4)
        height = self.parent.spritedata[4] & 0xF

        if width == 0 or height == 0:
            self.spritebox.shown = True
            self.drawPlatformImage = False
            del self.size
        else:
            self.spritebox.shown = False
            self.drawPlatformImage = True
            self.size = (width * 16, height * 16)


class SpriteImage_GiantSpikeBall(SLib.SpriteImage_Static):  # 98
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GiantSpikeBall'],
            (-24, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantSpikeBall', 'giant_spike_ball.png')


class SpriteImage_PipeEnemyGenerator(SLib.SpriteImage):  # 99
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    def dataChanged(self):
        self.spritebox.size = (16, 16)
        direction = (self.parent.spritedata[5] & 0xF) & 3
        if direction in (0, 1):  # vertical pipe
            self.spritebox.size = (32, 16)
        elif direction in (2, 3):  # horizontal pipe
            self.spritebox.size = (16, 32)

        self.yOffset = 0
        if direction in (2, 3):
            self.yOffset = -16


class SpriteImage_Swooper(SLib.SpriteImage_Static):  # 100
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Swooper'],
            (2, 0),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Swooper', 'swooper.png')


class SpriteImage_Bobomb(SLib.SpriteImage_Static):  # 101
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Bobomb'],
            (-8, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Bobomb', 'bobomb.png')


class SpriteImage_Broozer(SLib.SpriteImage_Static):  # 102
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Broozer'],
            (-9, -17),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Broozer', 'broozer.png')


class SpriteImage_PlatformGenerator(SpriteImage_WoodenPlatform):  # 103
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.yOffset = 16
        self.aux.append(SLib.AuxiliaryImage(parent, 24, 24))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        self.width = self.parent.spritedata[5] & 0xF0
        direction = self.parent.spritedata[3] & 0xF

        # adjust offset since each direction is slightly different
        if direction == 0: # up
            self.yOffset = 22 / self.scale
        elif direction == 1: # down
            self.yOffset = -22 / self.scale
        else: # right, left
            self.yOffset = 0

        # setup direction preview arrow
        self.showArrow = True
        self.arrowDir = direction

        # length 0 results in the same width as length 4
        if self.width == 0:
            self.width = 64

        # override the x offset for the "glitchy" effect caused by length 0
        if self.width in {16, 24}:
            self.width = 24
            self.xOffset = -4
        else:
            self.width += 4 / self.scale
            self.xOffset = -2 / self.scale

        self.color = 0

        # Draw a direction arrow
        dirStr = ('Up', 'Down', 'Right', 'Left')[self.arrowDir % 4]
        self.aux[0].image = ImageCache[f'DirectionArrow{dirStr}']
        self.aux[0].setPos(int(((self.width - 16) / 2) * self.scale), 0)

        self.aux[0].setIsBehindSprite(False)
        self.aux[0].alpha = 0.25
        self.aux[0].hover = False


class SpriteImage_AmpNormal(SpriteImage_Amp):  # 104
    pass


class SpriteImage_Pokey(SLib.SpriteImage):  # 105
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.dimensions = (-4, 0, 24, 32)

    @staticmethod
    def loadImages():
        if 'PokeyTop' in ImageCache:
            return
        ImageCache['PokeyTop'] = SLib.GetPixmap('pokey_top.png')
        ImageCache['PokeyMiddle'] = SLib.GetPixmap('pokey_middle.png')
        ImageCache['PokeyBottom'] = SLib.GetPixmap('pokey_bottom.png')

    def dataChanged(self):
        # get the height
        height = self.parent.spritedata[5] & 7
        self.height = (height * 16) + 16 + 25
        self.yOffset = 16 - self.height

    def paint(self, painter):
        painter.drawPixmap(0, 0, ImageCache['PokeyTop'])
        painter.drawTiledPixmap(0, 37, 36, int(self.height * self.scale - 61), ImageCache['PokeyMiddle'])
        painter.drawPixmap(0, int(self.height * self.scale - 24), ImageCache['PokeyBottom'])


class SpriteImage_LinePlatform(SpriteImage_WoodenPlatform):  # 106
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.yOffset = 8

    def dataChanged(self):
        # get width
        self.width = (self.parent.spritedata[5] & 0xF) << 4

        # length=0 becomes length=4
        if self.width == 0:
            self.width = 64
        # override this for the "glitchy" effect caused by length=0
        if self.width == 16:
            self.width = 24

        # reposition platform
        self.xOffset = 32 - (self.width / 2) - (2 / self.scale)

        if self.width == 0 or self.width > 24:
            self.width += 4 / self.scale
        else:
            self.xOffset += 2 / self.scale

        color = (self.parent.spritedata[4] & 0xF0) >> 4
        if color > 1:
            color = 0
        self.color = color


class SpriteImage_RotationControlledPassBetaPlatform(SpriteImage_UnusedBlockPlatform):  # 107
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.isDark = True
        self.width = 16

    def dataChanged(self):
        size = self.parent.spritedata[4]
        height = (size & 0xF) + 1

        self.yOffset = -(height - 1) * 8
        self.height = height * 16


class SpriteImage_AmpLine(SpriteImage_Amp):  # 108
    pass


class SpriteImage_ChainBall(SLib.SpriteImage_StaticMultiple):  # 109
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    @staticmethod
    def loadImages():
        if 'ChainBallU' in ImageCache:
            return
        ImageCache['ChainBallU'] = SLib.GetPixmap('chainball_up.png')
        ImageCache['ChainBallR'] = SLib.GetPixmap('chainball_right.png')
        ImageCache['ChainBallD'] = SLib.GetPixmap('chainball_down.png')
        ImageCache['ChainBallL'] = SLib.GetPixmap('chainball_left.png')

    def dataChanged(self):
        direction = self.parent.spritedata[5] & 3
        if direction > 3:
            direction = 0

        if direction & 1 == 0:  # horizontal
            self.size = (96, 38)
        else:  # vertical
            self.size = (37, 96)

        if direction == 0:  # right
            self.image = ImageCache['ChainBallR']
            self.offset = (3, -8.5)
        elif direction == 1:  # up
            self.image = ImageCache['ChainBallU']
            self.offset = (-8.5, -81.5)
        elif direction == 2:  # left
            self.image = ImageCache['ChainBallL']
            self.offset = (-83, -11)
        elif direction == 3:  # down
            self.image = ImageCache['ChainBallD']
            self.offset = (-11, 3.5)

        super().dataChanged()


class SpriteImage_Sunlight(SLib.SpriteImage):  # 110
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        i = ImageCache['Sunlight']
        sunlightAux = SLib.AuxiliaryImage_FollowsRect(parent, i.width(), i.height())
        sunlightAux.realimage = i
        sunlightAux.alignment = Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight
        sunlightAux.hover = False
        self.aux.append(sunlightAux)

        # Moving the sunlight when a repaint occured is overkill and causes an
        # infinite loop. Alternative idea: Only move the sunlight when
        # - scrolling or
        # - zooming
        # This causes small visual bugs while moving the sprite, but moving this
        # sprite makes little sense, so I guess it's fine.

        slot = self.moveSunlight

        # scrolling
        scene = self.parent.scene()
        if scene is None:
            return
        view = scene.views()[0]
        horizontalScrollBar = view.horizontalScrollBar()
        verticalScrollBar = view.verticalScrollBar()
        if horizontalScrollBar is None or verticalScrollBar is None:
            return
        horizontalScrollBar.valueChanged.connect(slot)
        verticalScrollBar.valueChanged.connect(slot)

        # Zooming
        globals_.mainWindow.ZoomWidget.slider.valueChanged.connect(slot)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Sunlight', 'sunlight.png')

    def paint(self, painter):
        self.moveSunlight()
        SLib.SpriteImage.paint(self, painter)

    def moveSunlight(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage_FollowsRect):
            return

        try:
            SLib.loadIfNotInImageCache('Sunlight', 'sunlight.png')

            if not SLib.RealViewEnabled:
                self.aux[0].realimage = None
                return

            zone = self.parent.nearestZone(True)
            if zone is None:
                self.aux[0].realimage = None
                return

            zoneRect = QtCore.QRectF(zone.objx * self.scale, zone.objy * self.scale, zone.width * self.scale, zone.height * self.scale)
            scene = self.parent.scene()
            if scene is None:
                return
            view = scene.views()[0]
            viewport = view.viewport()
            if viewport is None:
                return
            viewRect = view.mapToScene(viewport.rect()).boundingRect()
            bothRect = zoneRect & viewRect

            if bothRect.getRect() == (0, 0, 0, 0):
                # The zone is out of view -> hide the image
                self.aux[0].realimage = None
                return

            self.aux[0].realimage = ImageCache['Sunlight']
            self.aux[0].move(*bothRect.getRect())
        except RuntimeError:
            # happens if the parent was deleted
            pass


class SpriteImage_Blooper(SLib.SpriteImage_Static):  # 111
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Blooper'],
            (-3, -10),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Blooper', 'blooper.png')


class SpriteImage_BlooperBabies(SLib.SpriteImage_Static):  # 112
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['BlooperBabies'],
            (-5, -10),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BlooperBabies', 'blooper_babies.png')


class SpriteImage_Flagpole(SLib.SpriteImage):  # 113
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.image = ImageCache['Flagpole']

        self.aux.append(SLib.AuxiliaryImage(parent, 144, 149))
        self.offset = (-34, -144)
        self.size = (73 / self.scale, 160)

    @staticmethod
    def loadImages():
        if 'Flagpole' in ImageCache:
            return
        ImageCache['Flagpole'] = SLib.GetPixmap('flagpole.png')
        ImageCache['FlagpoleSecret'] = SLib.GetPixmap('flagpole_secret.png')
        ImageCache['Castle'] = SLib.GetPixmap('castle.png')
        ImageCache['CastleSecret'] = SLib.GetPixmap('castle_secret.png')
        ImageCache['SnowCastle'] = SLib.GetPixmap('snow_castle.png')
        ImageCache['SnowCastleSecret'] = SLib.GetPixmap('snow_castle_secret.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        # get the info (mimic the way the game does it)
        exit_type = self.parent.spritedata[2] >> 4
        snow_type = self.parent.spritedata[5] & 0xF
        value = exit_type + snow_type * 2

        if value == 0:
            show_snow = show_secret = False
        elif value == 1:
            show_snow = False
            show_secret = True
        elif value == 2:
            show_snow = True
            show_secret = False
        else:
            show_snow = show_secret = True

        if show_secret:
            suffix = "Secret"
        else:
            suffix = ""

        self.image = ImageCache['Flagpole' + suffix]

        if show_snow:
            self.aux[0].image = ImageCache['SnowCastle' + suffix]
            self.aux[0].setPos(362, 94)
        else:
            self.aux[0].image = ImageCache['Castle' + suffix]
            self.aux[0].setPos(362, 101)

    def paint(self, painter):
        if self.image is None:
            return

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_FlameCannon(SLib.SpriteImage_StaticMultiple):  # 114
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.height = 64

    @staticmethod
    def loadImages():
        if 'FlameCannonR' in ImageCache:
            return
        transform90 = QtGui.QTransform()
        transform270 = QtGui.QTransform()
        transform90.rotate(90)
        transform270.rotate(270)

        image = SLib.GetImage('continuous_flame_cannon.png')
        if image is None:
            return

        ImageCache['FlameCannonR'] = QtGui.QPixmap.fromImage(image)
        ImageCache['FlameCannonD'] = QtGui.QPixmap.fromImage(image.transformed(transform90))
        ImageCache['FlameCannonL'] = QtGui.QPixmap.fromImage(image.mirrored(True, False))
        ImageCache['FlameCannonU'] = QtGui.QPixmap.fromImage(image.transformed(transform270).mirrored(True, False))

    def dataChanged(self):
        direction = self.parent.spritedata[5] & 15
        if direction > 3:
            direction = 0

        if direction == 0:  # right
            del self.offset
        elif direction == 1:  # left
            self.offset = (-48, 0)
        elif direction == 2:  # up
            self.offset = (0, -48)
        elif direction == 3:  # down
            del self.offset

        directionstr = 'RLUD'[direction]
        self.image = ImageCache[f'FlameCannon{directionstr}']

        super().dataChanged()


class SpriteImage_Cheep(SLib.SpriteImage):  # 115
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.aux.append(SLib.AuxiliaryTrackObject(self.parent, 24, 24, SLib.AuxiliaryTrackObject.Horizontal))

    @staticmethod
    def loadImages():
        if 'CheepGreen' in ImageCache:
            return
        ImageCache['CheepRedLeft'] = SLib.GetPixmap('cheep_red.png')
        ImageCache['CheepRedRight'] = QtGui.QPixmap.fromImage(SLib.GetImage('cheep_red.png').mirrored(True, False))
        ImageCache['CheepRedAtYou'] = SLib.GetPixmap('cheep_red_atyou.png')
        ImageCache['CheepGreen'] = SLib.GetPixmap('cheep_green.png')
        ImageCache['CheepYellow'] = SLib.GetPixmap('cheep_yellow.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        type = self.parent.spritedata[5] & 0xF
        if type in (1, 7):
            self.image = ImageCache['CheepGreen']
        elif type == 8:
            self.image = ImageCache['CheepYellow']
        elif type == 5:
            self.image = ImageCache['CheepRedAtYou']
        else:
            self.image = ImageCache['CheepRedLeft']
        self.size = (self.image.width() / self.scale, self.image.height() / self.scale)

        if type == 3:
            distance = ((self.parent.spritedata[3] & 0xF) + 1) * 16
            self.aux[0].setSize((distance * 2) + 16, 16)
            self.aux[0].setPos(-distance * self.scale, 0)
        else:
            self.aux[0].setSize(0, 24)

    def paint(self, painter):
        if self.image is None:
            return

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_CoinCheep(SLib.SpriteImage):  # 116
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'CheepRedLeft' in ImageCache:
            return
        ImageCache['CheepRedLeft'] = SLib.GetPixmap('cheep_red.png')
        ImageCache['CheepRedRight'] = QtGui.QPixmap.fromImage(SLib.GetImage('cheep_red.png').mirrored(True, False))
        ImageCache['CheepRedAtYou'] = SLib.GetPixmap('cheep_red_atyou.png')
        ImageCache['CheepGreen'] = SLib.GetPixmap('cheep_green.png')
        ImageCache['CheepYellow'] = SLib.GetPixmap('cheep_yellow.png')

    def dataChanged(self):

        waitFlag = self.parent.spritedata[5] & 1
        if waitFlag:
            self.spritebox.shown = False
            self.image = ImageCache['CheepRedAtYou']
        else:
            type = self.parent.spritedata[2] >> 4
            if type & 3 == 3:
                self.spritebox.shown = True
                self.image = None
            elif type < 7:
                self.spritebox.shown = False
                self.image = self.image = ImageCache['CheepRedRight']
            else:
                self.spritebox.shown = False
                self.image = self.image = ImageCache['CheepRedLeft']

        if self.image is not None:
            self.size = (self.image.width() / self.scale, self.image.height() / self.scale)

    def paint(self, painter):
        if self.image is None:
            return
        painter.drawPixmap(0, 0, self.image)


class SpriteImage_PulseFlameCannon(SLib.SpriteImage_StaticMultiple):  # 117
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.height = 112

    @staticmethod
    def loadImages():
        if 'PulseFlameCannonR' in ImageCache:
            return
        transform90 = QtGui.QTransform()
        transform270 = QtGui.QTransform()
        transform90.rotate(90)
        transform270.rotate(270)

        onImage = SLib.GetImage('synchro_flame_jet.png')
        if onImage is None:
            return

        ImageCache['PulseFlameCannonR'] = QtGui.QPixmap.fromImage(onImage)
        ImageCache['PulseFlameCannonD'] = QtGui.QPixmap.fromImage(onImage.transformed(transform90))
        ImageCache['PulseFlameCannonL'] = QtGui.QPixmap.fromImage(onImage.mirrored(True, False))
        ImageCache['PulseFlameCannonU'] = QtGui.QPixmap.fromImage(
            onImage.transformed(transform270).mirrored(True, False))

    def dataChanged(self):

        direction = self.parent.spritedata[5] & 15
        if direction > 3:
            direction = 0

        if direction == 0:
            del self.offset
        elif direction == 1:
            self.offset = (-96, 0)
        elif direction == 2:
            self.offset = (0, -96)
        elif direction == 3:
            del self.offset

        directionstr = 'RLUD'[direction]
        self.image = ImageCache[f'PulseFlameCannon{directionstr}']

        super().dataChanged()


class SpriteImage_DryBones(SLib.SpriteImage_Static):  # 118
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['DryBones'],
            (-7, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('DryBones', 'drybones.png')


class SpriteImage_GiantDryBones(SLib.SpriteImage_Static):  # 119
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GiantDryBones'],
            (-13, -24),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantDryBones', 'giant_drybones.png')


class SpriteImage_SledgeBro(SLib.SpriteImage_Static):  # 120
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SledgeBro'],
            (-8, -28.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SledgeBro', 'sledgebro.png')


# TODO: Properly implement 'down & right' track
class SpriteImage_OneWayPlatform(SpriteImage_WoodenPlatform):  # 122
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        width = self.parent.spritedata[5] & 0xF
        if width < 2:
            width = 1
        self.width = width * 32 + 32

        self.aux.append(SLib.AuxiliaryTrackObject(parent, self.width, 16, SLib.AuxiliaryTrackObject.Horizontal))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        width = self.parent.spritedata[5] & 0xF
        if width < 2:
            width = 1
        self.width = width * 32 + (52 / self.scale)

        self.xOffset = self.width * -0.5

        self.color = ((self.parent.spritedata[4] & 0xF0) >> 4) & 1

        distance = (self.parent.spritedata[3] & 0xF0) >> 4
        direction = self.parent.spritedata[3] & 0xF

        if distance != 0 or direction != 4:
            if distance == 1:
                increment = 14
            else:
                increment = 16

            self.aux[0].setRotation(0)

            if direction <= 1:  # horizontal
                self.aux[0].direction = 2
                self.aux[0].setSize(self.width, self.height + (distance * 16 * increment))
            elif direction <= 3:  # vertical
                self.aux[0].direction = 1
                self.aux[0].setSize(self.width + (distance * 16 * increment), self.height)
            else:  # down & right
                self.aux[0].direction = 1
                self.aux[0].setSize((self.width - (16 * width)) + (distance * 16 * increment), self.height)
                self.aux[0].setRotation(45)

            if direction == 1 or direction == 2:  # right, down
                self.aux[0].setPos(0, 0)
            elif direction == 3:  # left
                self.aux[0].setPos(-(distance * increment) * 24, 0)
            elif direction == 0:  # up
                self.aux[0].setPos(0, -(distance * increment) * 24)
            else: # down & right
                self.aux[0].setPos(self.width + (16 * width), -8)
        else:
            self.aux[0].setSize(0, 0)


class SpriteImage_UnusedCastlePlatform(SLib.SpriteImage):  # 123
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.parent.setZValue(24999)

        self.aux.append(SLib.AuxiliaryImage(parent, 384, 410))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnusedCastlePlatform', 'unused_castle_platform.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        rawSize = self.parent.spritedata[4] >> 4

        if rawSize != 0:
            widthInBlocks = rawSize * 4
        else:
            widthInBlocks = 8

        topRadiusInBlocks = widthInBlocks / 10
        heightInBlocks = widthInBlocks + topRadiusInBlocks

        self.aux[0].image = ImageCache['UnusedCastlePlatform'].scaled(widthInBlocks * 24, int(heightInBlocks * 24))
        self.aux[0].setPos(-(self.aux[0].image.width() / 2), (-topRadiusInBlocks * 16) * self.scale)


class SpriteImage_FenceKoopaHorz(SLib.SpriteImage_StaticMultiple):  # 125
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (-3, -12)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FenceKoopaHG', 'fencekoopa_horz.png')
        SLib.loadIfNotInImageCache('FenceKoopaHR', 'fencekoopa_horz_red.png')

    def dataChanged(self):
        color = self.parent.spritedata[5] & 1
        if color == 1:
            self.image = ImageCache['FenceKoopaHR']
        else:
            self.image = ImageCache['FenceKoopaHG']

        super().dataChanged()


class SpriteImage_FenceKoopaVert(SLib.SpriteImage_StaticMultiple):  # 126
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.offset = (-2, -12)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FenceKoopaVG', 'fencekoopa_vert.png')
        SLib.loadIfNotInImageCache('FenceKoopaVR', 'fencekoopa_vert_red.png')

    def dataChanged(self):

        color = self.parent.spritedata[5] & 1
        if color == 1:
            self.image = ImageCache['FenceKoopaVR']
        else:
            self.image = ImageCache['FenceKoopaVG']

        super().dataChanged()


class SpriteImage_FlipFence(SLib.SpriteImage_Static):  # 127
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FlipFence'],
            (-4, -8),
        )
        parent.setZValue(24999)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FlipFence', 'flipfence.png')


class SpriteImage_FlipFenceLong(SLib.SpriteImage_Static):  # 128
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FlipFenceLong'],
            (4, 0),
        )
        parent.setZValue(24999)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FlipFenceLong', 'flipfence_long.png')


class SpriteImage_4Spinner(SLib.SpriteImage_Static):  # 129
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['4Spinner'],
            (-97 / 1.5, -48),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('4Spinner', '4spinner.png')

    def dataChanged(self):
        super().dataChanged()
        self.alpha = 0.6 if (self.parent.spritedata[2] >> 4) & 1 else 1


class SpriteImage_Wiggler(SLib.SpriteImage_Static):  # 130
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Wiggler'],
            (0, -12),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Wiggler', 'wiggler.png')


class SpriteImage_Boo(SLib.SpriteImage):  # 131
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        booAuxImage = SLib.AuxiliaryImage(parent, 50, 51)
        booAuxImage.image = ImageCache['Boo1']
        booAuxImage.setPos(-6, -6)

        self.aux.append(booAuxImage)

        self.dimensions = (-1, -4, 22, 22)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Boo1', 'boo1.png')


class SpriteImage_UnusedBlockPlatform1(SpriteImage_UnusedBlockPlatform):  # 132
    def dataChanged(self):
        self.width = ((self.parent.spritedata[5] & 0xF) + 1) * 16
        self.height = ((self.parent.spritedata[5] >> 4) + 1) * 16


class SpriteImage_StalagmitePlatform(SLib.SpriteImage):  # 133
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        stalagmiteAuxImage = SLib.AuxiliaryImage(parent, 48, 156)
        stalagmiteAuxImage.image = ImageCache['StalagmitePlatformBottom']
        stalagmiteAuxImage.setPos(24, 60)

        self.aux.append(stalagmiteAuxImage)

        self.image = ImageCache['StalagmitePlatformTop']
        self.dimensions = (0, -8, 64, 40)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('StalagmitePlatformTop', 'stalagmite_platform_top.png')
        SLib.loadIfNotInImageCache('StalagmitePlatformBottom', 'stalagmite_platform_bottom.png')

    def paint(self, painter):
        if self.image is None:
            return

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_Crow(SLib.SpriteImage_Static):  # 134
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Crow'],
            (-3, -2),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Crow', 'crow.png')


class SpriteImage_HangingPlatform(SLib.SpriteImage_Static):  # 135
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        hangingPlatformAuxImage = SLib.AuxiliaryImage(parent, 11, 378)
        hangingPlatformAuxImage.image = ImageCache['HangingPlatformTop']
        hangingPlatformAuxImage.setPos(138, -378)
        self.aux.append(hangingPlatformAuxImage)

        self.image = ImageCache['HangingPlatformBottom']
        self.size = (192, 32)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('HangingPlatformTop', 'hanging_platform_top.png')
        SLib.loadIfNotInImageCache('HangingPlatformBottom', 'hanging_platform_bottom.png')


class SpriteImage_RotBulletLauncher(SLib.SpriteImage):  # 136
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.dimensions = (-8 / 1.5, 0, 40 / 1.5, 16)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RotLauncherCannonL', 'bullet_cannon_rot_L.png')
        SLib.loadIfNotInImageCache('RotLauncherCannonR', 'bullet_cannon_rot_R.png')
        SLib.loadIfNotInImageCache('RotLauncherPivot', 'bullet_cannon_rot_P.png')

    def dataChanged(self):
        pieces = self.parent.spritedata[3] & 15
        pieces = min(pieces, 7)
        self.yOffset = -pieces * 16
        self.height = (pieces + 1) * 16

    def paint(self, painter):
        pieces = (self.parent.spritedata[3] & 15) + 1
        pieces = min(pieces, 8)
        pivot1_4 = self.parent.spritedata[4] & 15
        pivot5_8 = self.parent.spritedata[4] >> 4
        startleft1_4 = self.parent.spritedata[5] & 15
        startleft5_8 = self.parent.spritedata[5] >> 4

        pivots = [pivot1_4, pivot5_8]
        startleft = [startleft1_4, startleft5_8]

        ysize = self.height * self.scale

        for piece in range(pieces):
            bitpos = 1 << (piece & 3)
            if pivots[piece // 4] & bitpos:
                painter.drawPixmap(7, int(ysize - (piece + 1) * 24), ImageCache['RotLauncherPivot'])
            else:
                xo = 8
                image = ImageCache['RotLauncherCannonR']
                if startleft[piece // 4] & bitpos:
                    transform = QtGui.QTransform()
                    transform.rotate(180)
                    image = ImageCache['RotLauncherCannonL']
                    xo = 0
                painter.drawPixmap(xo, int(ysize - (piece + 1) * 24 - 1), image)


class SpriteImage_SkewerDown(SpriteImage_Skewer):  # 137
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'down'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 64, SLib.AuxiliaryTrackObject.Vertical))

        self.dimensions = (0, 16 - self.VertSpikeLength, 66, self.VertSpikeLength)


class SpriteImage_Water(SpriteImage_LiquidOrFog):  # 138
    def __init__(self, parent):
        super().__init__(parent)

        self.crest = ImageCache['LiquidWaterCrest']
        self.mid = ImageCache['LiquidWater']
        self.rise = ImageCache['LiquidWaterRiseCrest']
        self.riseCrestless = ImageCache['LiquidWaterRise']

        self.top = self.parent.objy

    @staticmethod
    def loadImages():
        if 'LiquidWater' in ImageCache:
            return
        ImageCache['LiquidWater'] = SLib.GetPixmap('liquid_water.png')
        ImageCache['LiquidWaterCrest'] = SLib.GetPixmap('liquid_water_crest.png')
        ImageCache['LiquidWaterRise'] = SLib.GetPixmap('liquid_water_rise.png')
        ImageCache['LiquidWaterRiseCrest'] = SLib.GetPixmap('liquid_water_rise_crest.png')
        ImageCache['LiquidWaterFull'] = SLib.GetPixmap('liquid_water_full.png')

    def dataChanged(self):
        self.locId = self.parent.spritedata[5] & 0x7F
        self.drawCrest = self.parent.spritedata[4] & 8 == 0

        self.risingHeight = (self.parent.spritedata[3] & 0xF) << 4
        self.risingHeight |= self.parent.spritedata[4] >> 4
        if self.parent.spritedata[2] & 15 > 7:  # falling
            self.risingHeight = -self.risingHeight

        if not self.drawCrest and self.locId == 0:
            self.mid = ImageCache['LiquidWaterFull']
        else:
            self.mid = ImageCache['LiquidWater']

        super().dataChanged()

    def positionChanged(self):
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_Lava(SpriteImage_LiquidOrFog):  # 139
    def __init__(self, parent):
        super().__init__(parent)

        self.crest = ImageCache['LiquidLavaCrest']
        self.mid = ImageCache['LiquidLava']
        self.rise = ImageCache['LiquidLavaRiseCrest']
        self.riseCrestless = ImageCache['LiquidLavaRise']

        self.top = self.parent.objy

    @staticmethod
    def loadImages():
        if 'LiquidLava' in ImageCache:
            return
        ImageCache['LiquidLava'] = SLib.GetPixmap('liquid_lava.png')
        ImageCache['LiquidLavaCrest'] = SLib.GetPixmap('liquid_lava_crest.png')
        ImageCache['LiquidLavaRise'] = SLib.GetPixmap('liquid_lava_rise.png')
        ImageCache['LiquidLavaRiseCrest'] = SLib.GetPixmap('liquid_lava_rise_crest.png')

    def dataChanged(self):
        self.locId = self.parent.spritedata[5] & 0x7F
        self.drawCrest = self.parent.spritedata[4] & 8 == 0

        self.risingHeight = (self.parent.spritedata[3] & 0xF) << 4
        self.risingHeight |= self.parent.spritedata[4] >> 4
        if self.parent.spritedata[2] & 15 > 7:  # falling
            self.risingHeight = -self.risingHeight

        super().dataChanged()

    def positionChanged(self):
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_SkewerUp(SpriteImage_Skewer):  # 140
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'up'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 64, SLib.AuxiliaryTrackObject.Vertical))

        self.dimensions = (0, 0, 66, self.VertSpikeLength)


class SpriteImage_SkewerRight(SpriteImage_Skewer):  # 141
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'right'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 64, 16, SLib.AuxiliaryTrackObject.Horizontal))

        self.dimensions = (16 - self.HorzSpikeLength, 0, self.HorzSpikeLength, 66)


class SpriteImage_SkewerLeft(SpriteImage_Skewer):  # 142
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'left'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 64, 16, SLib.AuxiliaryTrackObject.Horizontal))

        self.dimensions = (0, 0, self.HorzSpikeLength, 66)


class SpriteImage_Arrow(SLib.SpriteImage_StaticMultiple):  # 143
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    @staticmethod
    def loadImages():
        if 'Arrow0' in ImageCache:
            return
        for i in range(8):
            ImageCache[f'Arrow{i}'] = SLib.GetPixmap(f'arrow_{i}.png')

    def dataChanged(self):
        ArrowOffsets = [(4, 1), (7, 7), (1, 4), (7, -2), (4, 0), (-2, -2), (0, 4), (-2, 7)]

        direction = self.parent.spritedata[5] & 7
        self.image = ImageCache[f'Arrow{direction}']

        self.width = self.image.width() / 1.5
        self.height = self.image.height() / 1.5
        # dividing here so the tuple looks more readable and the images can use pixels instead of units for their offsets
        self.offset = (ArrowOffsets[direction][0] / 1.5, ArrowOffsets[direction][1] / 1.5)

        super().dataChanged()


class SpriteImage_RedCoin(SLib.SpriteImage_Static):  # 144
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['RedCoin'],
        )


class SpriteImage_FloatingBarrel(SLib.SpriteImage_Static):  # 145
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            offset = (-16, -9)
        )

        img = ImageCache['FloatingBarrel']
        self.width = (img.width() / self.scale) + 1
        self.height = (img.height() / self.scale) + 2

        floatingBarrelAuxImage = SLib.AuxiliaryImage(parent, img.width(), img.height())
        floatingBarrelAuxImage.image = img
        self.aux.append(floatingBarrelAuxImage)

        path = QtGui.QPainterPath()
        path.lineTo(QtCore.QPointF(self.width * self.scale, 0))

        self.aux.append(SLib.AuxiliaryPainterPath(parent, path, img.width(),
            SLib.OutlinePen.width() if SLib.OutlinePen else 1, 0, 36))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FloatingBarrel', 'barrel_floating.png')

    def dataChanged(self):
        # Don't let SLib.SpriteImage_Static reset size
        SLib.SpriteImage.dataChanged(self)


class SpriteImage_ChainChomp(SLib.SpriteImage_Static):  # 146
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ChainChomp'],
            (-90, -32),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ChainChomp', 'chain_chomp.png')


class SpriteImage_Coin(SLib.SpriteImage_StaticMultiple):  # 147
    @staticmethod
    def loadImages():
        if 'CoinF' in ImageCache:
            return

        iceblock = SLib.GetPixmap('iceblock00.png')
        if iceblock is None:
            return

        pix = QtGui.QPixmap(24, 24)
        pix.fill(Qt.GlobalColor.transparent)
        paint = QtGui.QPainter(pix)
        paint.setOpacity(0.9)
        paint.drawPixmap(0, 0, iceblock)
        paint.setOpacity(0.6)
        paint.drawPixmap(0, 0, ImageCache['Coin'])
        del paint
        ImageCache['CoinF'] = pix

        ImageCache['CoinBubble'] = SLib.GetPixmap('coin_bubble.png')

    def dataChanged(self):
        type = self.parent.spritedata[5] & 0xF

        if type == 0:
            self.image = ImageCache['Coin']
            self.offset = (0, 0)
        elif type == 0xF:
            self.image = ImageCache['CoinF']
            self.offset = (0, 0)
        elif type in (1, 2, 4):
            self.image = ImageCache['CoinBubble']
            self.offset = (-4, -4)
        else:
            self.image = ImageCache['SpecialCoin']
            self.offset = (0, 0)

        super().dataChanged()


class SpriteImage_Spring(SLib.SpriteImage_Static):  # 148
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Spring'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Spring', 'spring.png')

    def dataChanged(self):
        offset = (self.parent.spritedata[5] >> 4) & 1
        self.xOffset = 8 if offset else 0

        super().dataChanged()


class SpriteImage_RotationControllerSpinning(SLib.SpriteImage):  # 149
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.parent.setZValue(100000)


class SpriteImage_Porcupuffer(SLib.SpriteImage_Static):  # 151
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Porcupuffer'],
            (-16, -18),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Porcupuffer', 'porcu_puffer.png')


class SpriteImage_QSwitchUnused(common.SpriteImage_Switch):  # 153
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.switchType = 'Q'

    def dataChanged(self):
        self.offset = (0, 0)
        super().dataChanged()


class SpriteImage_StarCoinLineControlled(SpriteImage_StarCoin):  # 155
    pass


class SpriteImage_RedCoinRing(SLib.SpriteImage):  # 156
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        redCoinRingAuxImage = SLib.AuxiliaryImage(parent, 76, 95)
        redCoinRingAuxImage.image = ImageCache['RedCoinRing']
        redCoinRingAuxImage.setPos(-10, -15)
        redCoinRingAuxImage.hover = False
        self.aux.append(redCoinRingAuxImage)

        self.dimensions = (-10, -8, 37, 48)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RedCoinRing', 'redcoinring.png')

        overlays = (
            ('Fire', ImageCache['BlockContents3']),
            ('Prop', ImageCache['BlockContents4']),
            ('Peng', ImageCache['BlockContents5']),
            ('IceF', ImageCache['BlockContents15']),
        )
        for name, image in overlays:
            newPix = QtGui.QPixmap(ImageCache['RedCoinRing'])
            painter = QtGui.QPainter(newPix)
            painter.setOpacity(0.8)
            painter.drawPixmap(26, 36, image)
            del painter
            ImageCache['RedCoinRing' + name] = newPix

    def dataChanged(self):
        item = (self.parent.spritedata[5] >> 4) & 0x3
        shifted = self.parent.spritedata[5] & 1
        self.xOffset = -2 if shifted else -10

        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        itemStrs = ('Fire', 'Prop', 'Peng', 'IceF')
        self.aux[0].image = ImageCache['RedCoinRing' + itemStrs[item]]


class SpriteImage_BigBrick(SLib.SpriteImage_StaticMultiple):  # 157
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BigBrick', 'big_brick.png')
        SLib.loadIfNotInImageCache('ShipKey', 'ship_key.png')
        SLib.loadIfNotInImageCache('5Coin', '5_coin.png')

        if 'YoshiFire' not in ImageCache:
            pix = QtGui.QPixmap(48, 24)
            pix.fill(Qt.GlobalColor.transparent)
            paint = QtGui.QPainter(pix)
            paint.drawPixmap(0, 0, ImageCache['BlockContents9'])
            paint.drawPixmap(24, 0, ImageCache['BlockContents3'])
            del paint
            ImageCache['YoshiFire'] = pix

        for power in range(16):
            if power in (0, 8, 12, 13):
                ImageCache[f'BigBrick{power}'] = ImageCache['BigBrick']
                continue

            x = y = 24
            overlay = ImageCache[f'BlockContents{power}']
            if power == 9:
                overlay = ImageCache['YoshiFire']
                x = 12
            elif power == 10:
                overlay = ImageCache['5Coin']
            elif power == 14:
                overlay = ImageCache['ShipKey']
                x, y = 22, 18

            new = QtGui.QPixmap(ImageCache['BigBrick'])
            paint = QtGui.QPainter(new)
            paint.drawPixmap(x, y, overlay)
            del paint
            ImageCache[f'BigBrick{power}'] = new

    def dataChanged(self):

        power = self.parent.spritedata[5] & 0xF
        self.image = ImageCache[f'BigBrick{power}']
        super().dataChanged()


class SpriteImage_FireSnake(SLib.SpriteImage_StaticMultiple):  # 158
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FireSnakeWait', 'fire_snake_0.png')
        SLib.loadIfNotInImageCache('FireSnake', 'fire_snake_1.png')

    def dataChanged(self):

        move = self.parent.spritedata[5] & 15
        if move == 1:
            del self.size
            self.yOffset = 0
            self.image = ImageCache['FireSnakeWait']
        else:
            self.size = (20, 32)
            self.yOffset = -16
            self.image = ImageCache['FireSnake']

        super().dataChanged()


class SpriteImage_UnusedBlockPlatform2(SpriteImage_UnusedBlockPlatform):  # 160
    def dataChanged(self):
        self.width = ((self.parent.spritedata[4] & 0xF) + 1) * 16
        self.height = ((self.parent.spritedata[4] >> 4) + 1) * 16
        self.xOffset = (self.parent.spritedata[3] & 0xF)
        self.yOffset = ((self.parent.spritedata[3] >> 4) & 0xF)


class SpriteImage_PipeBubbles(SLib.SpriteImage_StaticMultiple):  # 161
    @staticmethod
    def loadImages():
        if 'PipeBubblesU' in ImageCache:
            return
        transform90 = QtGui.QTransform()
        transform180 = QtGui.QTransform()
        transform270 = QtGui.QTransform()
        transform90.rotate(90)
        transform180.rotate(180)
        transform270.rotate(270)

        image = SLib.GetImage('pipe_bubbles.png')
        if image is None:
            return

        ImageCache['PipeBubblesU'] = QtGui.QPixmap.fromImage(image)
        ImageCache['PipeBubblesR'] = QtGui.QPixmap.fromImage(image.transformed(transform90))
        ImageCache['PipeBubblesD'] = QtGui.QPixmap.fromImage(image.transformed(transform180))
        ImageCache['PipeBubblesL'] = QtGui.QPixmap.fromImage(image.transformed(transform270))

    def dataChanged(self):

        direction = self.parent.spritedata[5] & 15
        if direction == 0 or direction > 3:
            self.dimensions = (0, -52, 32, 53)
            direction = 'U'
        elif direction == 1:
            self.dimensions = (0, 16, 32, 53)
            direction = 'D'
        elif direction == 2:
            self.dimensions = (16, -16, 53, 32)
            direction = 'R'
        elif direction == 3:
            self.dimensions = (-52, -16, 53, 32)
            direction = 'L'

        self.image = ImageCache[f'PipeBubbles{direction}']

        super().dataChanged()


class SpriteImage_SnakeBlock(SLib.SpriteImage):  # 166
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SnakeBlock', 'snake_block.png')

    def dataChanged(self):
        length = self.parent.spritedata[5] & 15
        self.width = (length + 3) * 16

    def paint(self, painter):
        endpiece = ImageCache['SnakeBlock']
        painter.drawPixmap(0, 0, endpiece)
        painter.drawTiledPixmap(24, 0, int((self.width * self.scale) - 48), 24, ImageCache['SnakeBlock'])
        painter.drawPixmap(int((self.width * self.scale) - 24), 0, endpiece)


class SpriteImage_ChestnutGoomba(SLib.SpriteImage_Static):  # 170
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ChestnutGoomba'],
            (-6, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ChestnutGoomba', 'chestnut_goomba.png')


class SpriteImage_PowerupBubble(SLib.SpriteImage_Static):  # 171
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MushroomBubble'],
            (-8, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MushroomBubble', 'powerup_bubble.png')


class SpriteImage_ScrewMushroomWithBolt(SpriteImage_ScrewMushroom):  # 172
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.hasBolt = True


class SpriteImage_GiantFloatingLog(SLib.SpriteImage_Static):  # 173
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GiantFloatingLog'],
            (-152, -32),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantFloatingLog', 'giant_floating_log.png')


class SpriteImage_OneWayGate(SLib.SpriteImage_StaticMultiple):  # 174
    @staticmethod
    def loadImages():
        if '1WayGate00' in ImageCache:
            return

        # This loop generates all one-way gate images from a single image
        gate = SLib.GetImage('one_way_gate.png')
        if gate is None:
            return

        for flip in (0, 1):
            for direction in range(4):
                if flip:
                    newgate = QtGui.QPixmap.fromImage(gate.mirrored(True, False))
                else:
                    newgate = QtGui.QPixmap.fromImage(gate)

                width = 24
                height = 60  # constants, from the PNG
                xsize = width if direction in (0, 1) else height
                ysize = width if direction in (2, 3) else height
                rotValue = 0
                xpos = 0
                ypos = 0
                if direction == 1:
                    rotValue = 180
                    xpos = -width
                    ypos = -height
                elif direction == 2:
                    rotValue = 270
                    xpos = -width
                    ypos = 0
                elif direction == 3:
                    rotValue = 90
                    xpos = 0
                    ypos = -height

                dest = QtGui.QPixmap(xsize, ysize)
                dest.fill(Qt.GlobalColor.transparent)
                p = QtGui.QPainter(dest)
                p.rotate(rotValue)
                p.drawPixmap(xpos, ypos, newgate)
                del p

                ImageCache[f'1WayGate{flip}{direction}'] = dest

    def dataChanged(self):

        flag = (self.parent.spritedata[5] >> 4) & 1
        direction = self.parent.spritedata[5] & 3
        self.image = ImageCache[f'1WayGate{flag}{direction}']

        direction = min(direction, 3)
        self.offset = (
            (0, -22),
            (0, -2),
            (-22, 0),
            (-2, 0),
        )[direction]

        super().dataChanged()


class SpriteImage_FlyingQBlock(SLib.SpriteImage):  # 175
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.dimensions = (-12, -16, 42, 32)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FlyingQBlock', 'flying_qblock.png')

    def paint(self, painter):
        theme = self.parent.spritedata[4] >> 4
        content = self.parent.spritedata[5] & 0xF

        if theme > 3:
            theme = 0

        if content == 2:
            content = 17
        elif content in (8, 9, 10, 12, 13, 14):
            content = 0

        painter.drawPixmap(0, 0, ImageCache['FlyingQBlock'])
        painter.drawPixmap(18, 23, ImageCache[f'Blocks{theme}'])
        painter.drawPixmap(18, 23, ImageCache[f'BlockContents{content}'])


class SpriteImage_RouletteBlock(SLib.SpriteImage_StaticMultiple):  # 176
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['RouletteBlock'],
            (-4, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RouletteBlock', 'roulette.png')

        overlays = (
            ('Fire', ImageCache['BlockContents3']),
            ('Prop', ImageCache['BlockContents4']),
            ('IceF', ImageCache['BlockContents15']),
            ('Peng', ImageCache['BlockContents5']),
        )
        for name, image in overlays:
            newPix = QtGui.QPixmap(ImageCache['RouletteBlock'])
            painter = QtGui.QPainter(newPix)
            painter.drawPixmap(6, 6, image)
            del painter
            ImageCache['RouletteBlock' + name] = newPix

    def dataChanged(self):
        item = self.parent.spritedata[5] & 0x3

        itemStrs = ('Fire', 'Prop', 'IceF', 'Peng')
        self.image = ImageCache['RouletteBlock' + itemStrs[item]]

        super().dataChanged()


class SpriteImage_FireChomp(SLib.SpriteImage_Static):  # 177
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FireChomp'],
            (-2, -20),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FireChomp', 'fire_chomp.png')


class SpriteImage_ScalePlatform(SLib.SpriteImage):  # 178
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (0, -16 / 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'WoodenPlatformL' not in ImageCache:
            ImageCache['WoodenPlatformL'] = SLib.GetPixmap('wood_platform_left.png')
            ImageCache['WoodenPlatformM'] = SLib.GetPixmap('wood_platform_middle.png')
            ImageCache['WoodenPlatformR'] = SLib.GetPixmap('wood_platform_right.png')
        if 'ScaleRopeH' not in ImageCache:
            ImageCache['ScaleRopeH'] = SLib.GetPixmap('scale_rope_horz.png')
            ImageCache['ScaleRopeV'] = SLib.GetPixmap('scale_rope_vert.png')
            ImageCache['ScalePulley'] = SLib.GetPixmap('scale_pulley.png')

    def dataChanged(self):
        info1 = self.parent.spritedata[4]
        info2 = self.parent.spritedata[5]
        self.platformWidth = (info1 & 0xF0) >> 4
        if self.platformWidth > 12:
            self.platformWidth = -1

        self.ropeLengthLeft = info1 & 0xF
        self.ropeLengthRight = (info2 & 0xF0) >> 4
        self.ropeWidth = info2 & 0xF

        ropeWidth = self.ropeWidth * 16
        platformWidth = (self.platformWidth + 3) * 16
        self.width = ropeWidth + platformWidth + (8 / 1.5)

        maxRopeHeight = max(self.ropeLengthLeft, self.ropeLengthRight)
        self.height = maxRopeHeight * 16 + 19
        if maxRopeHeight == 0:
            self.height += 8

        self.xOffset = -(self.platformWidth + 3) * 8 - (2 / 1.5)

    def paint(self, painter):
        ropeThickness = 6

        # this is FUN!! (not)
        ropeLeft = int(self.ropeLengthLeft * 24 + 4)
        if self.ropeLengthLeft == 0:
            ropeLeft += 12

        ropeRight = int(self.ropeLengthRight * 24 + 4)
        if self.ropeLengthRight == 0:
            ropeRight += 12

        ropeWidth = int(self.ropeWidth * 24 + 12)
        platformWidth = int((self.platformWidth + 3) * 24)

        ropeX = int(platformWidth / 2 - 1)

        painter.drawTiledPixmap(ropeX + 10, 0, ropeWidth - 26, ropeThickness, ImageCache['ScaleRopeH'])

        ropeVertImage = ImageCache['ScaleRopeV']
        painter.drawTiledPixmap(ropeX, 10, ropeThickness, ropeLeft - ropeThickness, ropeVertImage)
        painter.drawTiledPixmap(ropeX + ropeWidth - 12, 10, ropeThickness, ropeRight - ropeThickness, ropeVertImage)

        pulleyImage = ImageCache['ScalePulley']
        painter.drawPixmap(ropeX, 0, pulleyImage)
        painter.drawPixmap(ropeX + ropeWidth - 26, 0, pulleyImage)

        platforms = [(0, ropeLeft), (ropeX + ropeWidth - int(platformWidth / 2) - 7, ropeRight)]
        for x, y in platforms:
            painter.drawPixmap(x, y, ImageCache['WoodenPlatformL'])
            painter.drawTiledPixmap(x + 26, y, (platformWidth - 48), 24, ImageCache['WoodenPlatformM'])
            painter.drawPixmap(x + platformWidth - 22, y, ImageCache['WoodenPlatformR'])


class SpriteImage_SpecialExit(SLib.SpriteImage):  # 179
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 0, 0))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryRectOutline):
            return

        w = (self.parent.spritedata[4] & 15) + 1
        h = (self.parent.spritedata[5] >> 4) + 1
        if w == 1 and h == 1:  # no point drawing a 1x1 outline behind the self.parent
            self.aux[0].setSize(0, 0)
            return
        self.aux[0].setSize(w * 24, h * 24)


class SpriteImage_CheepChomp(SLib.SpriteImage_Static):  # 180
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['CheepChomp'],
            (-32, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CheepChomp', 'cheep_chomp.png')


class SpriteImage_EventDoor(SpriteImage_Door):  # 182
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.alpha = 0.5


class SpriteImage_ToadBalloon(SLib.SpriteImage_Static):  # 185
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ToadBalloon'],
            (-4, -4),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ToadBalloon', 'toad_balloon.png')


class SpriteImage_PlayerBlock(SLib.SpriteImage_Static):  # 187
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PlayerBlock'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PlayerBlock', 'player_block.png')


class SpriteImage_MidwayFlag(SLib.SpriteImage_Static):  # 188
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MidwayFlag'],
            (1 / 1.5, -55 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MidwayFlag', 'midway_flag.png')


class SpriteImage_LarryKoopa(SLib.SpriteImage_Static):  # 189
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LarryKoopa'],
            (-17, -33),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LarryKoopa', 'Larry_Koopa.png')


class SpriteImage_TiltingGirderUnused(SLib.SpriteImage_Static):  # 190
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['TiltingGirder'],
            (0, -18),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('TiltingGirder', 'tilting_girder.png')


class SpriteImage_TileEvent(common.SpriteImage_TileEvent):  # 191
    def __init__(self, parent):
        super().__init__(parent)
        self.notAllowedTypes = [2, 5, 7]

    def getTileFromType(self, type):
        if type == 0:
            return SLib.GetTile(55)

        if type == 1:
            return SLib.GetTile(48)

        if type == 3:
            return SLib.GetTile(52)

        if type == 4:
            return SLib.GetTile(51)

        if type == 6:
            return SLib.GetTile(45)

        if type == 12:
            return SLib.GetTile(256 * 3 + 67)

        if type == 14:
            return SLib.GetTile(256)

        return None


class SpriteImage_LarryKoopaCastleBoss(SLib.SpriteImage):  # 192
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        larryKoopaAuxImage = SLib.AuxiliaryImage(parent, 528, 240)
        larryKoopaAuxImage.image = ImageCache['LarryKoopaCastleBoss']
        larryKoopaAuxImage.setPos(48, 192)
        self.aux.append(larryKoopaAuxImage)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 0, 288))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LarryKoopaCastleBoss', 'larry_castle_boss.png')


class SpriteImage_Urchin(SLib.SpriteImage_Static):  # 193
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Urchin'],
            (-12, -14),
        )

        track = SLib.AuxiliaryTrackObject(
            parent, 16, 16, SLib.AuxiliaryTrackObject.Vertical
        )
        track.setPos(self.width * 0.75 - 12, self.height * 0.75 - 12)
        track.setIsBehindSprite(False)
        self.aux.append(track)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Urchin', 'urchin.png')

    def dataChanged(self):
        super().dataChanged()
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        distance = ((self.parent.spritedata[5] & 0xF0) << 1) | 8
        horizontal = (self.parent.spritedata[5] & 1) == 1

        if horizontal:
            self.aux[0].direction = SLib.AuxiliaryTrackObject.Horizontal
            self.aux[0].setSize(distance + 8, 16)
            self.aux[0].setPos((self.width - distance) * 0.75 - 8, self.height * 0.75 - 12)
        else:
            self.aux[0].direction = SLib.AuxiliaryTrackObject.Vertical
            self.aux[0].setSize(16, distance + 8)
            self.aux[0].setPos(self.width * 0.75 - 12, (self.height - distance) * 0.75 - 8)

class SpriteImage_MegaUrchin(SLib.SpriteImage_Static):  # 194
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MegaUrchin'],
            (-48, -46),
        )

        track = SLib.AuxiliaryTrackObject(
            parent, 16, 16, SLib.AuxiliaryTrackObject.Vertical
        )
        track.setPos(self.width * 0.75 - 12, self.height * 0.75 - 12)
        track.setIsBehindSprite(False)
        self.aux.append(track)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MegaUrchin', 'mega_urchin.png')

    def dataChanged(self):
        super().dataChanged()
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        distance = ((self.parent.spritedata[5] & 0xF0) << 1) | 8
        horizontal = (self.parent.spritedata[5] & 1) == 1

        if horizontal:
            self.aux[0].direction = SLib.AuxiliaryTrackObject.Horizontal
            self.aux[0].setSize(distance + 8, 16)
            self.aux[0].setPos((self.width - distance) * 0.75 - 8, self.height * 0.75 - 12)
        else:
            self.aux[0].direction = SLib.AuxiliaryTrackObject.Vertical
            self.aux[0].setSize(16, distance + 8)
            self.aux[0].setPos(self.width * 0.75 - 12, (self.height - distance) * 0.75 - 8)


class SpriteImage_HuckitCrab(SLib.SpriteImage_StaticMultiple):  # 195
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
        )
        self.yOffset = -5 / self.scale

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('HuckitCrabL', 'huckit_crab_left.png')
        SLib.loadIfNotInImageCache('HuckitCrabR', 'huckit_crab_right.png')

    def dataChanged(self):
        direction = self.parent.spritedata[5]

        if direction == 1: # Right
            self.image = ImageCache['HuckitCrabR']
            self.xOffset = -2 / self.scale
        else: # Left
            self.image = ImageCache['HuckitCrabL']
            self.xOffset = -22 / self.scale

        super().dataChanged()


class SpriteImage_Fishbones(SLib.SpriteImage_StaticMultiple):  # 196
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FishbonesL'],
            (0, -2)
        )
        self.aux.append(SLib.AuxiliaryTrackObject(
            parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal
        ))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        direction = self.parent.spritedata[5] >> 4
        distance = self.parent.spritedata[5] & 0xF

        # distance values > 1 result in a distance of 9
        if distance == 0:
            distance = 5
        elif distance == 1:
            distance = 7
        else:
            distance = 9

        self.aux[0].setSize(distance * 16, 16)
        self.aux[0].setPos(distance * -12 + 12, 2)

        if direction == 1:
            self.image = ImageCache['FishbonesR']
        else:
            self.image = ImageCache['FishbonesL']

        super().dataChanged()

    @staticmethod
    def loadImages():
        if 'FishbonesL' in ImageCache:
            return
        Fishbones = SLib.GetImage('fishbones.png')
        if Fishbones is None:
            return

        ImageCache['FishbonesL'] = QtGui.QPixmap.fromImage(Fishbones)
        ImageCache['FishbonesR'] = QtGui.QPixmap.fromImage(Fishbones.mirrored(True, False))


class SpriteImage_Clam(SLib.SpriteImage_StaticMultiple):  # 197
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (-29, -54)

    @staticmethod
    def loadImages():
        if 'ClamEmpty' in ImageCache:
            return

        if 'PSwitch' not in ImageCache:
            pSwitch = SLib.GetImage('p_switch.png')
            if pSwitch is None:
                return

            ImageCache['PSwitch'] = QtGui.QPixmap.fromImage(pSwitch)
            ImageCache['PSwitchU'] = QtGui.QPixmap.fromImage(pSwitch.mirrored(True, True))

        SLib.loadIfNotInImageCache('ClamEmpty', 'clam.png')

        overlays = (
            (26, 22, 'Star', ImageCache['StarCoin']),
            (40, 42, '1Up', ImageCache['BlockContents11']),
            (42, 42, 'PSwitch', ImageCache['PSwitch']),
            (42, 42, 'PSwitchU', ImageCache['PSwitchU']),
        )
        for x, y, clamName, overlayImage in overlays:
            newPix = QtGui.QPixmap(ImageCache['ClamEmpty'])
            painter = QtGui.QPainter(newPix)
            painter.setOpacity(0.6)
            painter.drawPixmap(x, y, overlayImage)
            del painter
            ImageCache['Clam' + clamName] = newPix

        # 2 coins special case
        newPix = QtGui.QPixmap(ImageCache['ClamEmpty'])
        painter = QtGui.QPainter(newPix)
        painter.setOpacity(0.6)
        painter.drawPixmap(28, 42, ImageCache['Coin'])
        painter.drawPixmap(52, 42, ImageCache['Coin'])
        del painter
        ImageCache['Clam2Coin'] = newPix

    def dataChanged(self):

        holds = self.parent.spritedata[5] & 0xF
        switchdir = self.parent.spritedata[4] & 0xF

        holdsStr = 'Empty'
        if holds == 1:
            holdsStr = 'Star'
        elif holds == 2:
            holdsStr = '2Coin'
        elif holds == 3:
            holdsStr = '1Up'
        elif holds == 4:
            if switchdir == 1:
                holdsStr = 'PSwitchU'
            else:
                holdsStr = 'PSwitch'

        self.image = ImageCache['Clam' + holdsStr]

        super().dataChanged()


class SpriteImage_GiantGoomba(SLib.SpriteImage_Static):  # 198
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GiantGoomba'],
            (-6, -19),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantGoomba', 'giant_goomba.png')


class SpriteImage_MegaGoomba(SLib.SpriteImage_Static):  # 199
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MegaGoomba'],
            (-11, -37),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MegaGoomba', 'mega_goomba.png')


class SpriteImage_Microgoomba(SLib.SpriteImage_Static):  # 200
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Microgoomba'],
            (4, 8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Microgoomba', 'microgoomba.png')


class SpriteImage_Icicle(SLib.SpriteImage_StaticMultiple):  # 201
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('IcicleSmallS', 'icicle_small_static.png')
        SLib.loadIfNotInImageCache('IcicleLargeS', 'icicle_large_static.png')

    def dataChanged(self):

        size = self.parent.spritedata[5] & 1
        if size == 0:
            self.image = ImageCache['IcicleSmallS']
        else:
            self.image = ImageCache['IcicleLargeS']

        super().dataChanged()


class SpriteImage_MGCannon(SLib.SpriteImage_Static):  # 202
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MGCannon'],
            (-19 / 1.5, -40),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MGCannon', 'mg_cannon.png')


class SpriteImage_Chest(SLib.SpriteImage_StaticMultiple):  # 203
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Chest'],
            (-12, -10),
        )

        itemAuxImage = SLib.AuxiliaryImage(parent, 24, 24)
        itemAuxImage.setIsBehindSprite(False)
        itemAuxImage.setPos(18, 8)
        self.aux.append(itemAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Chest', 'chest.png')

    def dataChanged(self):
        pipeAlign = (self.parent.spritedata[2] >> 4) & 1
        if pipeAlign:
            self.yOffset = -13 / self.scale
        else:
            self.yOffset = -10

        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        # Render item
        chestType = self.parent.spritedata[4] & 0xF
        if chestType == 0:
            item = self.parent.spritedata[5] & 0xF
            # Hide for 'Nothing' values (or Random)
            if item < 2 or item > 8:
                self.aux[0].alpha = 0.0
                return
            else:
                self.aux[0].alpha = 1.0

            itemsIdx = [2, 3, 4, 5, 6, 7, 15]
            self.aux[0].image = ImageCache[f'BlockContents{itemsIdx[item-2]}']
        else: # Mushroom
            self.aux[0].image = ImageCache['BlockContents2']

        super().dataChanged()


class SpriteImage_RollObjSpawner(SLib.SpriteImage_StaticMultiple):  # 204
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.yOffset = -16

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpikeBall', 'spike_ball.png')
        SLib.loadIfNotInImageCache('RollingBarrel', 'barrel_rolling.png')

    def dataChanged(self):
        barrel = (self.parent.spritedata[2] >> 4) & 1
        if barrel:
            self.image = ImageCache['RollingBarrel']
        else:
            self.image = ImageCache['SpikeBall']

        super().dataChanged()


class SpriteImage_GiantBubbleNormal(SpriteImage_GiantBubble):  # 205
    pass


class SpriteImage_Zoom(SLib.SpriteImage):  # 206
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 0, 0))

    def dataChanged(self):
        super().dataChanged()
        if not isinstance(self.aux[0], SLib.AuxiliaryRectOutline):
            return

        w = self.parent.spritedata[5]
        h = self.parent.spritedata[4]
        if w == 0 and h == 0:  # no point drawing a 1x1 outline behind the self.parent
            self.aux[0].setSize(0, 0, 0, 0)
            return
        self.aux[0].setSize(w * 24, h * 24, 0, 24 - (h * 24))


class SpriteImage_QBlock(SpriteImage_Block):  # 207
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49


class SpriteImage_QBlockUnused(SpriteImage_Block):  # 208
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49
        self.eightIsMushroom = True
        self.twelveIsMushroom = True


class SpriteImage_BrickBlock(SpriteImage_Block):  # 209
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48


class SpriteImage_BowserJr1stController(SLib.SpriteImage):  # 211
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        bowserJr1stAuxImage = SLib.AuxiliaryImage(parent, 672, 80)
        bowserJr1stAuxImage.image = ImageCache['BowserJr1stController']
        bowserJr1stAuxImage.setPos(-504, -55)
        self.aux.append(bowserJr1stAuxImage)

        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, -504, -312))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BowserJr1stController', 'boss_controller_bowserjr_1.png')


class SpriteImage_RollingHill(SLib.SpriteImage):  # 212

    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.RollingHillSizes = [0, 18 * 16, 32 * 16, 50 * 16, 64 * 16, 10 * 16, 14 * 16, 20 * 16, 0, 0, 0, 0, 0, 0, 0, 0]

        size = (self.parent.spritedata[3] >> 4) & 0xF
        realSize = self.RollingHillSizes[size]

        self.aux.append(SLib.AuxiliaryCircleOutline(parent, realSize))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryCircleOutline):
            return

        size = (self.parent.spritedata[3] >> 4) & 0xF
        if size != 0:
            realSize = self.RollingHillSizes[size]
        else:
            adjust = self.parent.spritedata[4]
            realSize = 32 * (adjust + 1)

        self.aux[0].setSize(realSize)
        self.aux[0].update()


class SpriteImage_FreefallPlatform(SLib.SpriteImage_Static):  # 214
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FreefallGH'],
        )
        self.parent.setZValue(24999)

        pathNodeAuxRect = SLib.AuxiliaryRectOutline(parent, 24, 24, 0, 0)
        pathNodeAuxRect.setIsBehindSprite(False)
        self.aux.append(pathNodeAuxRect)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FreefallGH', 'freefall_gh_platform.png')


class SpriteImage_Poison(SpriteImage_LiquidOrFog):  # 216
    def __init__(self, parent):
        super().__init__(parent)

        self.crest = ImageCache['LiquidPoisonCrest']
        self.mid = ImageCache['LiquidPoison']
        self.rise = ImageCache['LiquidPoisonRiseCrest']
        self.riseCrestless = ImageCache['LiquidPoisonRise']

        self.top = self.parent.objy

    @staticmethod
    def loadImages():
        if 'LiquidPoison' in ImageCache:
            return
        ImageCache['LiquidPoison'] = SLib.GetPixmap('liquid_poison.png')
        ImageCache['LiquidPoisonCrest'] = SLib.GetPixmap('liquid_poison_crest.png')
        ImageCache['LiquidPoisonRise'] = SLib.GetPixmap('liquid_poison_rise.png')
        ImageCache['LiquidPoisonRiseCrest'] = SLib.GetPixmap('liquid_poison_rise_crest.png')

    def dataChanged(self):
        self.locId = self.parent.spritedata[5] & 0x7F
        self.drawCrest = self.parent.spritedata[4] & 8 == 0

        self.risingHeight = (self.parent.spritedata[3] & 0xF) << 4
        self.risingHeight |= self.parent.spritedata[4] >> 4
        if self.parent.spritedata[2] & 15 > 7:  # falling
            self.risingHeight = -self.risingHeight

        super().dataChanged()

    def positionChanged(self):
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_LineBlock(common.SpriteImage_LineBlock):  # 219

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LineBlock', 'lineblock.png')

    def dataChanged(self):
        self.setLineBlockImage(ImageCache['LineBlock'])

        super().dataChanged()


class SpriteImage_InvisibleBlock(SpriteImage_Block):  # 221
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.eightIsMushroom = True
        self.tilenum = 0x200 * 4


class SpriteImage_ConveyorSpike(SLib.SpriteImage_Static):  # 222
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SpikeU'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpikeU', 'spike_up.png')


class SpriteImage_SpringBlock(SLib.SpriteImage_StaticMultiple):  # 223
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpringBlock1', 'spring_block.png')
        SLib.loadIfNotInImageCache('SpringBlock2', 'spring_block_alt.png')

    def dataChanged(self):
        type = self.parent.spritedata[5] & 1
        self.image = ImageCache['SpringBlock2'] if type else ImageCache['SpringBlock1']

        super().dataChanged()


class SpriteImage_JumboRay(SLib.SpriteImage_StaticMultiple):  # 224
    @staticmethod
    def loadImages():
        if 'JumboRayL' in ImageCache:
            return
        Ray = SLib.GetImage('jumbo_ray.png')
        if Ray is None:
            return

        ImageCache['JumboRayL'] = QtGui.QPixmap.fromImage(Ray)
        ImageCache['JumboRayR'] = QtGui.QPixmap.fromImage(Ray.mirrored(True, False))

    def dataChanged(self):

        flyleft = self.parent.spritedata[4] & 15
        if flyleft:
            self.xOffset = 0
            self.image = ImageCache['JumboRayL']
        else:
            self.xOffset = -152
            self.image = ImageCache['JumboRayR']

        super().dataChanged()


class SpriteImage_FloatingCoin(SpriteImage_SpecialCoin):  # 225
    pass


class SpriteImage_GiantBubbleUnused(SpriteImage_GiantBubble):  # 226
    pass


class SpriteImage_PipeCannon(SLib.SpriteImage):  # 227
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        # self.aux[0] is the pipe image
        pipeAuxImage = SLib.AuxiliaryImage(parent, 24, 24)
        pipeAuxImage.hover = False
        self.aux.append(pipeAuxImage)

        # self.aux[1] is the trajectory indicator
        trajectoryIndicatorAuxImage = SLib.AuxiliaryPainterPath(parent, QtGui.QPainterPath(), 24, 24)
        trajectoryIndicatorAuxImage.fillFlag = False
        self.aux.append(trajectoryIndicatorAuxImage)
        pipeAuxImage.setZValue(trajectoryIndicatorAuxImage.zValue() + 1)

        self.size = (32, 64)

    @staticmethod
    def loadImages():
        if 'PipeCannon0' in ImageCache:
            return
        for i in range(7):
            pipeCannon = SLib.GetImage(f'pipe_cannon_{i}.png')
            if pipeCannon is None:
                continue

            ImageCache[f'PipeCannon{i}'] = QtGui.QPixmap.fromImage(pipeCannon)

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryImage)
            or not isinstance(self.aux[1], SLib.AuxiliaryPainterPath)
        ):
            return

        fireDirection = (self.parent.spritedata[5] & 0xF) % 7

        self.aux[0].image = ImageCache[f'PipeCannon{fireDirection}']

        path = None
        if fireDirection == 0:
            # 30 deg to the right
            self.aux[0].setSize(84, 101, 0, -5)
            path = QtGui.QPainterPath(QtCore.QPointF(0, 184))
            path.cubicTo(QtCore.QPointF(152, -24), QtCore.QPointF(168, -24), QtCore.QPointF(264, 48))
            path.lineTo(QtCore.QPointF(480, 216))
            self.aux[1].setSize(480, 216, 24, -120)
        elif fireDirection == 1:
            # 30 deg to the left
            self.aux[0].setSize(85, 101, -36, -5)
            path = QtGui.QPainterPath(QtCore.QPointF(480 - 0, 184))
            path.cubicTo(QtCore.QPointF(480 - 152, -24), QtCore.QPointF(480 - 168, -24), QtCore.QPointF(480 - 264, 48))
            path.lineTo(QtCore.QPointF(480 - 480, 216))
            self.aux[1].setSize(480, 216, -480 + 24, -120)
        elif fireDirection == 2:
            # 15 deg to the right
            self.aux[0].setSize(60, 102, 0, -6)
            path = QtGui.QPainterPath(QtCore.QPointF(0, 188))
            path.cubicTo(QtCore.QPointF(36, -36), QtCore.QPointF(60, -36), QtCore.QPointF(96, 84))
            path.lineTo(QtCore.QPointF(144, 252))
            self.aux[1].setSize(144, 252, 30, -156)
        elif fireDirection == 3:
            # 15 deg to the left
            self.aux[0].setSize(61, 102, -12, -6)
            path = QtGui.QPainterPath(QtCore.QPointF(144 - 0, 188))
            path.cubicTo(QtCore.QPointF(144 - 36, -36), QtCore.QPointF(144 - 60, -36), QtCore.QPointF(144 - 96, 84))
            path.lineTo(QtCore.QPointF(144 - 144, 252))
            self.aux[1].setSize(144, 252, -144 + 18, -156)
        elif fireDirection == 4:
            # Straight up
            self.aux[0].setSize(135, 132, -43, -35)
            path = QtGui.QPainterPath(QtCore.QPointF(26, 0))
            path.lineTo(QtCore.QPointF(26, 656))
            self.aux[1].setSize(48, 656, 0, -632)
        elif fireDirection == 5:
            # 45 deg to the right
            self.aux[0].setSize(90, 98, 0, -1)
            path = QtGui.QPainterPath(QtCore.QPointF(0, 320))
            path.lineTo(QtCore.QPointF(264, 64))
            path.cubicTo(QtCore.QPointF(348, -14), QtCore.QPointF(420, -14), QtCore.QPointF(528, 54))
            path.lineTo(QtCore.QPointF(1036, 348))
            self.aux[1].setSize(1036, 348, 24, -252)
        elif fireDirection == 6:
            # 45 deg to the left
            self.aux[0].setSize(91, 98, -42, -1)
            path = QtGui.QPainterPath(QtCore.QPointF(1036 - 0, 320))
            path.lineTo(QtCore.QPointF(1036 - 264, 64))
            path.cubicTo(QtCore.QPointF(1036 - 348, -14), QtCore.QPointF(1036 - 420, -14), QtCore.QPointF(1036 - 528, 54))
            path.lineTo(QtCore.QPointF(1036 - 1036, 348))
            self.aux[1].setSize(1036, 348, -1036 + 24, -252)

        if path is not None:
            self.aux[1].setPath(path)


class SpriteImage_ExtendShroom(SLib.SpriteImage):  # 228
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False
        self.parent.setZValue(24999)

    @staticmethod
    def loadImages():
        if 'ExtendShroomB' in ImageCache:
            return
        ImageCache['ExtendShroomB'] = SLib.GetPixmap('extend_shroom_big.png')
        ImageCache['ExtendShroomS'] = SLib.GetPixmap('extend_shroom_small.png')
        ImageCache['ExtendShroomC'] = SLib.GetPixmap('extend_shroom_cont.png')
        ImageCache['ExtendShroomStem'] = SLib.GetPixmap('extend_shroom_stem.png')

    def dataChanged(self):

        props = self.parent.spritedata[5]
        size = self.parent.spritedata[4] & 1
        self.start = (props & 0x10) >> 4
        stemlength = props & 0xF

        if size == 0:  # big
            self.image = ImageCache['ExtendShroomB']
            self.width = 160
        else:  # small
            self.image = ImageCache['ExtendShroomS']
            self.width = 96

        if self.start == 0:  # contracted
            self.indicator, self.image = self.image, ImageCache['ExtendShroomC']

        self.xOffset = 8 - (self.width / 2)
        self.height = (stemlength * 16) + 48

    def paint(self, painter):
        if self.image is None:
            return

        if self.start == 0: # contracted, so paint indicator
            painter.save()
            painter.setOpacity(0.5)
            painter.drawPixmap(0, 0, self.indicator)
            painter.restore()

            painter.drawPixmap(int(self.width * self.scale / 2 - 24), 0, self.image)
        else:
            painter.drawPixmap(0, 0, self.image)

        painter.drawTiledPixmap(
            int((self.width * self.scale) / 2 - 14),
            48,
            28,
            int((self.height * self.scale) - 48),
            ImageCache['ExtendShroomStem'],
        )


class SpriteImage_SandPillar(SLib.SpriteImage_Static):  # 229
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SandPillar'],
            (-33, -150),
        )
        self.alpha = 0.65

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SandPillar', 'sand_pillar.png')


class SpriteImage_Bramball(SLib.SpriteImage_Static):  # 230
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Bramball'],
            (-50 / 1.5, -71 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Bramball', 'bramball.png')


class SpriteImage_WiggleShroom(SLib.SpriteImage):  # 231
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False
        self.parent.setZValue(24999)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Vertical))

    @staticmethod
    def loadImages():
        if 'WiggleShroomL' in ImageCache:
            return
        ImageCache['WiggleShroomL'] = SLib.GetPixmap('wiggle_shroom_left.png')
        ImageCache['WiggleShroomM'] = SLib.GetPixmap('wiggle_shroom_middle.png')
        ImageCache['WiggleShroomR'] = SLib.GetPixmap('wiggle_shroom_right.png')
        ImageCache['WiggleShroomS'] = SLib.GetPixmap('wiggle_shroom_stem.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        width = (self.parent.spritedata[4] & 0xF0) >> 4
        long = (self.parent.spritedata[3] >> 2) & 1
        extends = (self.parent.spritedata[3] >> 5) & 1
        distance = self.parent.spritedata[3] & 3 # this is also the stem length

        self.xOffset = -(width * 8) - 20
        self.width = (width * 16) + 56
        self.wiggleleft = ImageCache['WiggleShroomL']
        self.wigglemiddle = ImageCache['WiggleShroomM']
        self.wiggleright = ImageCache['WiggleShroomR']
        self.wigglestem = ImageCache['WiggleShroomS']

        if extends:
            self.aux[0].setPos((self.width * 0.75) - 12, (-distance * 24))
            self.aux[0].setSize(16, (distance * 32))
            if long:
                self.height = 96
            else:
                self.height = 64
        else:
            self.aux[0].setSize(0, 0)
            self.height = (distance * 16) + 64

    def paint(self, painter):
        xsize = self.width * self.scale
        painter.drawPixmap(0, 0, self.wiggleleft)
        painter.drawTiledPixmap(18, 0, int(xsize - 36), 24, self.wigglemiddle)
        painter.drawPixmap(int(xsize - 18), 0, self.wiggleright)
        painter.drawTiledPixmap(int((xsize / 2) - 12), 24, 24, int((self.height * self.scale) - 24), self.wigglestem)


class SpriteImage_MechaKoopa(SLib.SpriteImage_Static):  # 232
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MechaKoopa'],
            (-8, -14),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MechaKoopa', 'mechakoopa.png')


class SpriteImage_Bulber(SLib.SpriteImage):  # 233
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.dimensions = (-35 / self.scale, -26 / self.scale, 59, 50)

        self.aux.append(SLib.AuxiliaryTrackObject(self.parent, 244, 244, SLib.AuxiliaryTrackObject.Horizontal))

        bulberAuxImage = SLib.AuxiliaryImage(parent, 243, 248)
        bulberAuxImage.image = ImageCache['BulberL']
        self.aux.append(bulberAuxImage)

    @staticmethod
    def loadImages():
        if 'BulberL' in ImageCache:
            return
        Bulber = SLib.GetImage('bulber.png')
        if Bulber is None:
            return

        ImageCache['BulberL'] = QtGui.QPixmap.fromImage(Bulber)
        ImageCache['BulberR'] = QtGui.QPixmap.fromImage(Bulber.mirrored(True, False))

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryTrackObject)
            or not isinstance(self.aux[1], SLib.AuxiliaryImage)
        ):
            return

        type = self.parent.spritedata[5] & 0xF
        if type == 1:
            distance = ((self.parent.spritedata[4] & 0xF) + 1) * 16
            isLeft = (self.parent.spritedata[4] >> 4) & 1
            self.aux[0].setSize((distance * 2) + 48, 16)
            self.aux[0].setPos((-distance * self.scale) + self.width - 48, self.height)
            if isLeft:
                self.aux[1].image = ImageCache['BulberL']
                self.aux[1].setPos(-8, 0)
                self.offset = (-35 / self.scale, -26 / self.scale)
            else:
                self.aux[1].image = ImageCache['BulberR']
                self.aux[1].setPos(0, 0)
                self.offset = (-27 / self.scale, -26 / self.scale)
        else:
            self.aux[0].setSize(0, 24)
            self.aux[1].image = ImageCache['BulberL']
            self.aux[1].setPos(-8, 0)


class SpriteImage_PCoin(SLib.SpriteImage_Static):  # 237
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PCoin'],
        )


class SpriteImage_Foo(SLib.SpriteImage_Static):  # 238
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Foo'],
            (-8, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Foo', 'foo.png')


class SpriteImage_GiantWiggler(SLib.SpriteImage_Static):  # 240
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GiantWiggler'],
            (-24, -64),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantWiggler', 'giant_wiggler.png')


class SpriteImage_FallingLedgeBar(SLib.SpriteImage_Static):  # 242
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FallingLedgeBar'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FallingLedgeBar', 'falling_ledge_bar.png')


# TODO: Make 'Filled Arrow' preview; Consider if it would be worth it to preview the formation repeats
class SpriteImage_CheepFormation(SLib.SpriteImage_Static):  # 247
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = True

        # Create auxes
        for _ in range(16):
            cheepRedLeftAuxImage = SLib.AuxiliaryImage(parent, 26, 24)
            cheepRedLeftAuxImage.image = ImageCache['CheepRedLeft']
            cheepRedLeftAuxImage.setIsBehindSprite(False)
            cheepRedLeftAuxImage.hover = False
            self.aux.append(cheepRedLeftAuxImage)

    @staticmethod
    def loadImages():
        if 'CheepRedLeft' in ImageCache:
            return
        ImageCache['CheepRedLeft'] = SLib.GetPixmap('cheep_red.png')
        ImageCache['CheepRedRight'] = QtGui.QPixmap.fromImage(SLib.GetImage('cheep_red.png').mirrored(True, False))

    def dataChanged(self):
        isLeft = (self.parent.spritedata[4] >> 4) & 0x1
        cheepNum = self.parent.spritedata[4] & 0xF
        doStretch = self.parent.spritedata[3] & 0x1
        formation = self.parent.spritedata[5] & 0xF
        if formation > 4:
            formation = 0

        # Setup stuff
        for i, aux in enumerate(self.aux):
            if not isinstance(aux, SLib.AuxiliaryImage):
                continue

            dirs = ['CheepRedRight', 'CheepRedLeft']
            aux.image = ImageCache[dirs[isLeft]]
            aux.alpha = 1.0 if i <= cheepNum else 0.0

        if formation == 0: # Arrow
            positions = [
                0,
                32, -32,
                64, -64,
                96, -96,
                128, -128,
                160, -160,
                192, -192,
                224, -224,
                256, -256
            ]

            for i, aux in enumerate(self.aux):
                if not isinstance(aux, SLib.AuxiliaryImage):
                    continue

                yAdj = 0.75 if doStretch else 0.5
                xAdj = 1 if isLeft else -1
                aux.setPos(abs(positions[i])*1.5 * xAdj, -positions[i]*1.5 * yAdj)
        elif formation == 1: # Filled Arrow
            for aux in self.aux:
                if not isinstance(aux, SLib.AuxiliaryImage):
                    continue
                aux.alpha = 0.0
        else: # Vertical, Diagonals
            for i, aux in enumerate(self.aux):
                if not isinstance(aux, SLib.AuxiliaryImage):
                    continue

                xAdj = 1 if isLeft else -1
                yAdj = 0.75 if doStretch else 1
                yVal = (i * 32) * self.scale
                xVal = 0 if formation == 2 else yVal

                if formation == 3: # Upwards Diagonal
                    yAdj *= -1
                aux.setPos(xVal*xAdj, yVal*yAdj)

        super().dataChanged()


class SpriteImage_EventDeactivBlock(SpriteImage_Block):  # 252
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49 # ? block


class SpriteImage_RotControlledCoin(SpriteImage_SpecialCoin):  # 253
    pass


class SpriteImage_RotControlledPipe(SpriteImage_Pipe):  # 254
    def dataChanged(self):
        self.length1 = self.length2 = (self.parent.spritedata[4] >> 4) + 2
        dir = self.parent.spritedata[4] & 3
        self.direction = 'URDL'[dir]
        super().dataChanged()


class SpriteImage_RotatingQBlock(SpriteImage_Block):  # 255
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49
        self.contentsNybble = 4
        self.twelveIsMushroom = True
        self.rotates = True


class SpriteImage_RotatingBrickBlock(SpriteImage_Block):  # 256
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48
        self.contentsNybble = 4
        self.twelveIsMushroom = True
        self.rotates = True


class SpriteImage_MoveWhenOnMetalLavaBlock(SLib.SpriteImage_StaticMultiple):  # 257
    @staticmethod
    def loadImages():
        if 'MetalLavaBlock0' in ImageCache:
            return
        ImageCache['MetalLavaBlock0'] = SLib.GetPixmap('lava_iron_block_0.png')
        ImageCache['MetalLavaBlock1'] = SLib.GetPixmap('lava_iron_block_1.png')
        ImageCache['MetalLavaBlock2'] = SLib.GetPixmap('lava_iron_block_2.png')

    def dataChanged(self):
        size = (self.parent.spritedata[5] & 0xF) % 3
        self.image = ImageCache[f'MetalLavaBlock{size}']

        super().dataChanged()


class SpriteImage_RegularDoor(SpriteImage_Door):  # 259
    pass


class SpriteImage_MovementController_TwoWayLine(SLib.SpriteImage):  # 260
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal))

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        direction = self.parent.spritedata[3] & 3
        distance = (self.parent.spritedata[5] >> 4) + 1

        if direction <= 1:  # horizontal
            self.aux[0].direction = 1
            self.aux[0].setSize(distance * 16, 16)
        else:  # vertical
            self.aux[0].direction = 2
            self.aux[0].setSize(16, distance * 16)

        if direction == 0 or direction == 3:  # right, down
            self.aux[0].setPos(0, 0)
        elif direction == 1:  # left
            self.aux[0].setPos((-distance * 24) + 24, 0)
        elif direction == 2:  # up
            self.aux[0].setPos(0, (-distance * 24) + 24)


class SpriteImage_OldStoneBlock_MovementControlled(SpriteImage_OldStoneBlock):  # 261
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.hasMovementAux = False


class SpriteImage_PoltergeistItem(SLib.SpriteImage):  # 262
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        poltergeistBlockAuxImage = SLib.AuxiliaryImage(parent, 60, 60)
        poltergeistBlockAuxImage.image = ImageCache['PoltergeistBlock']
        poltergeistBlockAuxImage.setPos(-28, -28) # (image_width_of_glow - tile-width) / 2; Same for every value that is a multiple of 14 here
        poltergeistBlockAuxImage.hover = False
        self.aux.append(poltergeistBlockAuxImage)

    @staticmethod
    def loadImages():
        if 'PoltergeistBlock' in ImageCache:
            return

        SLib.loadIfNotInImageCache('GhostHouseStand', 'ghost_house_stand.png')
        SLib.loadIfNotInImageCache('PoltergeistBlock', 'poltergeist_block.png')

        polterstand = SLib.GetPixmap('poltergeist_light.png')
        polterblock = SLib.GetPixmap('poltergeist_light.png')

        standpainter = QtGui.QPainter(polterstand)
        blockpainter = QtGui.QPainter(polterblock)

        standpainter.drawPixmap(28, 14, ImageCache['GhostHouseStand'])
        blockpainter.drawPixmap(28, 28, ImageCache['PoltergeistBlock'])

        del standpainter
        del blockpainter

        ImageCache['PoltergeistStand'] = polterstand
        ImageCache['PoltergeistBlock'] = polterblock

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        style = self.parent.spritedata[5] & 15
        if style == 0:
            self.offset = (0, 0)
            self.height = 16
            self.aux[0].setSize(80, 80)
            self.aux[0].image = ImageCache['PoltergeistBlock']
            self.aux[0].setPos(-28, -28)
        else:
            self.offset = (8, -16)
            self.height = 32
            self.aux[0].setSize(80, 80)
            self.aux[0].image = ImageCache['PoltergeistStand']
            self.aux[0].setPos(-28, -14)


class SpriteImage_WaterPiranha(SLib.SpriteImage_Static):  # 263
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['WaterPiranhaBody'],
            (-4 / 1.5, -30),
        )

        # Highest point
        ballAuxImage = SLib.AuxiliaryImage(parent, 38, 30)
        ballAuxImage.image = ImageCache['WaterPiranhaBall']
        ballAuxImage.setPos(2, -170)
        ballAuxImage.hover = True
        self.aux.append(ballAuxImage)

        # Lowest point
        lowestAuxImage = SLib.AuxiliaryImage(parent, 38, 30)
        lowestAuxImage.image = ImageCache['WaterPiranhaBall']
        lowestAuxImage.setPos(2, -24)
        lowestAuxImage.alpha = 0.5
        lowestAuxImage.hover = True
        self.aux.append(lowestAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('WaterPiranhaBody', 'water_piranha_body.png')
        SLib.loadIfNotInImageCache('WaterPiranhaBall', 'water_piranha_ball.png')


class SpriteImage_WalkingPiranha(SLib.SpriteImage_Static):  # 264
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['WalkPiranha'],
            (-4 / 1.5, -50),
        )
        self.aux.append(SLib.AuxiliaryTrackObject(parent, self.width, 16, SLib.AuxiliaryTrackObject.Horizontal))
        self.aux.append(SLib.AuxiliaryTrackObject(parent, self.width, 16, SLib.AuxiliaryTrackObject.Horizontal))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('WalkPiranha', 'walk_piranha.png')

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryTrackObject)
            or not isinstance(self.aux[1], SLib.AuxiliaryTrackObject)
        ):
            return

        distance = self.parent.spritedata[5] & 0xF
        sideLen = (distance + 2) * 16

        self.aux[0].setPos(6 / self.scale, 112 / self.scale)
        self.aux[0].setSize(sideLen, 16)

        self.aux[1].setPos(-(sideLen * self.scale) + (42 / self.scale), 112 / self.scale)
        self.aux[1].setSize(sideLen, 16)

        self.aux[0].update()
        self.aux[1].update()
        super().dataChanged()


class SpriteImage_FallingIcicle(SLib.SpriteImage_StaticMultiple):  # 265
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('IcicleSmall', 'icicle_small.png')
        SLib.loadIfNotInImageCache('IcicleLarge', 'icicle_large.png')

    def dataChanged(self):
        super().dataChanged()

        size = self.parent.spritedata[5] & 1
        if size == 0:
            self.image = ImageCache['IcicleSmall']
            self.height = 19
        else:
            self.image = ImageCache['IcicleLarge']
            self.height = 36


class SpriteImage_RotatingFence(SLib.SpriteImage):  # 266
    def __init__(self, parent):
        w, h = ImageCache['RotatingFence'].width(), ImageCache['RotatingFence'].height()
        super().__init__(parent)
        self.parent.setZValue(24999)

        rotatingFenceAuxImage = SLib.AuxiliaryImage(parent, w, h)
        rotatingFenceAuxImage.image = ImageCache['RotatingFence']
        rotatingFenceAuxImage.setPos(-((w / 2) + 90) / self.scale, -((h / 2) + 90) / self.scale)
        self.aux.append(rotatingFenceAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RotatingFence', 'rotating_chainlink.png')


class SpriteImage_TiltGrate(SLib.SpriteImage_StaticMultiple):  # 267
    @staticmethod
    def loadImages():
        if 'TiltGrateU' in ImageCache:
            return

        ImageCache['TiltGrateU'] = SLib.GetPixmap('tilt_grate_up.png')
        ImageCache['TiltGrateD'] = SLib.GetPixmap('tilt_grate_down.png')
        ImageCache['TiltGrateL'] = SLib.GetPixmap('tilt_grate_left.png')
        ImageCache['TiltGrateR'] = SLib.GetPixmap('tilt_grate_right.png')

    def dataChanged(self):
        direction = self.parent.spritedata[5] & 3
        direction = min(direction, 3)

        if direction < 2:
            self.size = (69, 166)
        else:
            self.size = (166, 69)

        if direction == 0:
            self.offset = (-50 / self.scale, -170 / self.scale)
            self.image = ImageCache['TiltGrateU']
        elif direction == 1:
            self.offset = (-50 / self.scale, 20 / self.scale)
            self.image = ImageCache['TiltGrateD']
        elif direction == 2:
            self.offset = (-218 / self.scale, -2 / self.scale)
            self.image = ImageCache['TiltGrateL']
        elif direction == 3:
            self.offset = (-28 / self.scale, -2 / self.scale)
            self.image = ImageCache['TiltGrateR']

        super().dataChanged()


class SpriteImage_LavaGeyser(SLib.SpriteImage_StaticMultiple):  # 268
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.parent.setZValue(24999)
        self.dimensions = (-37, -186, 69, 200)

    @staticmethod
    def loadImages():
        if 'LavaGeyser0' in ImageCache:
            return
        for i in range(7):
            lavaGeyser = SLib.GetImage(f'lava_geyser_{i}.png')
            if lavaGeyser is None:
                continue

            ImageCache[f'LavaGeyser{i}'] = QtGui.QPixmap.fromImage(lavaGeyser)

    def dataChanged(self):

        height = self.parent.spritedata[4] >> 4
        startsOn = self.parent.spritedata[5] & 1

        if height > 6:
            height = 0
        self.offset = (
            (-30, -170),
            (-28, -155),
            (-30, -155),
            (-43, -138),
            (-32, -105),
            (-26, -89),
            (-32, -34),
        )[height]

        self.alpha = 0.75 if startsOn else 0.5

        self.image = ImageCache[f'LavaGeyser{height}']

        super().dataChanged()


class SpriteImage_Parabomb(SLib.SpriteImage_Static):  # 269
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Parabomb'],
            (-2, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Parabomb', 'parabomb.png')


class SpriteImage_ScaredyRat(SLib.SpriteImage):  # 271
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ScaredyRat', 'scaredy_rat.png')

    def dataChanged(self):
        number = (self.parent.spritedata[5] >> 4) & 3
        direction = self.parent.spritedata[5] & 0xF

        self.width = (number + 1) * (ImageCache['ScaredyRat'].width() / 1.5)

        if direction == 0:  # Facing right
            self.xOffset = -self.width + 16
        else:
            self.xOffset = 0

    def paint(self, painter):
        direction = self.parent.spritedata[5] & 0xF

        rat = ImageCache['ScaredyRat']
        if direction == 1:
            rat = QtGui.QImage(rat)
            rat = QtGui.QPixmap.fromImage(rat.mirrored(True, False))

        painter.drawTiledPixmap(0, 0, int(self.width * self.scale), 24, rat)


class SpriteImage_IceBro(SLib.SpriteImage_Static):  # 272
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['IceBro'],
            (-5, -23),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('IceBro', 'icebro.png')


class SpriteImage_CastleGear(SLib.SpriteImage):  # 274
    def __init__(self, parent):
        super().__init__(parent)
        self.aux.append(SLib.AuxiliaryImage(parent, 456, 456))
        self.parent.setZValue(24999)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CastleGearL', 'castle_gear_large.png')
        SLib.loadIfNotInImageCache('CastleGearS', 'castle_gear_small.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        big = (self.parent.spritedata[4] & 0xF) & 1

        if big:
            self.aux[0].image = ImageCache['CastleGearL']
            self.aux[0].setPos(-216, -216)
        else:
            self.aux[0].image = ImageCache['CastleGearS']
            self.aux[0].setPos(-145, -145)

class SpriteImage_FiveEnemyRaft(SLib.SpriteImage_Static):  # 275
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['FiveEnemyRaft'],
            (0, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FiveEnemyRaft', '5_enemy_max_raft.png')


class SpriteImage_GhostDoor(SpriteImage_Door):  # 276
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.doorName = 'GhostDoor'
        self.doorDimensions = (0, 0, 34, 48)


class SpriteImage_TowerDoor(SpriteImage_Door):  # 277
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.doorName = 'TowerDoor'
        self.doorDimensions = (-2, -12, 53, 61)
        self.entranceOffset = (15, 66)


class SpriteImage_CastleDoor(SpriteImage_Door):  # 278
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.doorName = 'CastleDoor'
        self.doorDimensions = (-2, -12, 53, 61)
        self.entranceOffset = (15, 66)


class SpriteImage_GiantIceBlock(SLib.SpriteImage_StaticMultiple):  # 280
    @staticmethod
    def loadImages():
        if 'BigIceBlockEmpty' in ImageCache:
            return
        ImageCache['BigIceBlockEmpty'] = SLib.GetPixmap('big_ice_block_empty.png')
        ImageCache['BigIceBlockBobomb'] = SLib.GetPixmap('big_ice_block_bobomb.png')
        ImageCache['BigIceBlockSpikeBall'] = SLib.GetPixmap('big_ice_block_spikeball.png')

    def dataChanged(self):

        item = self.parent.spritedata[5] & 3
        if item > 2:
            item = 0

        if item == 0:
            self.image = ImageCache['BigIceBlockEmpty']
        elif item == 1:
            self.image = ImageCache['BigIceBlockBobomb']
        elif item == 2:
            self.image = ImageCache['BigIceBlockSpikeBall']

        super().dataChanged()


class SpriteImage_RiseFallWater(SpriteImage_LiquidOrFog):  # 285
    def __init__(self, parent):
        super().__init__(parent)

        self.crest = ImageCache['LiquidWaterCrest']
        self.mid = ImageCache['LiquidWater']
        self.rise = ImageCache['LiquidWaterRiseCrest']
        self.riseCrestless = ImageCache['LiquidWaterRise']

        self.top = self.parent.objy
        self.depth = 48

    @staticmethod
    def loadImages():
        if 'LiquidWater' in ImageCache:
            return
        ImageCache['LiquidWater'] = SLib.GetPixmap('liquid_water.png')
        ImageCache['LiquidWaterCrest'] = SLib.GetPixmap('liquid_water_crest.png')
        ImageCache['LiquidWaterRise'] = SLib.GetPixmap('liquid_water_rise.png')
        ImageCache['LiquidWaterRiseCrest'] = SLib.GetPixmap('liquid_water_rise_crest.png')

    def dataChanged(self):

        self.risingHeight = ((self.parent.spritedata[5] >> 4) & 0xF)* 2 + 2 # distance
        self.depth = (self.parent.spritedata[5] & 0xF) * 2 + 2

        if self.parent.spritedata[3] & 8:  # it Fall
            self.risingHeight = -self.risingHeight

        super().dataChanged()

    def realViewZone(self, painter, zoneRect):
        if self.rise is None or self.crest is None:
            return

        crest_rect = QtCore.QRectF()
        rise_rect = QtCore.QRectF()

        # Create the fill_rect (the area where the liquid or fog should be)
        fill_rect = QtCore.QRectF(zoneRect)
        fill_rect.setTop(self.top * self.scale)

        # Translate the fill_rect to be relative to the zone
        fill_rect.translate(-zoneRect.topLeft())

        # Determine where to put the rise image
        rise_rect = fill_rect.translated(0, -24 * self.risingHeight)

        # Determine what image to draw for the rise indicator
        rise_img = self.rise

        # Set the correct height
        rise_rect.setHeight(rise_img.height())

        # Determine crest & fill's dimensions
        crest_rect = QtCore.QRectF(fill_rect)

        # Limit the crest to not draw past its maximum dimensions
        if (self.depth*24 < self.crest.height()):
            crest_rect.setHeight(self.depth*24)
        else:
            crest_rect.setHeight(self.crest.height())
        fill_rect.setTop(crest_rect.bottom())
        fill_rect.setHeight(self.depth*24 - self.crest.height())

        # Draw everything
        painter.drawTiledPixmap(crest_rect, self.crest)
        painter.drawTiledPixmap(rise_rect, rise_img)
        painter.drawTiledPixmap(fill_rect, self.mid)


    def positionChanged(self):
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_WoodCircle(SLib.SpriteImage_StaticMultiple):  # 286
    @staticmethod
    def loadImages():
        if 'WoodCircle0' in ImageCache:
            return
        ImageCache['WoodCircle0'] = SLib.GetPixmap('wood_circle_0.png')
        ImageCache['WoodCircle1'] = SLib.GetPixmap('wood_circle_1.png')
        ImageCache['WoodCircle2'] = SLib.GetPixmap('wood_circle_2.png')

    def dataChanged(self):
        super().dataChanged()
        size = (self.parent.spritedata[5] & 0xF) % 3

        self.image = ImageCache[f'WoodCircle{size}']

        if size > 2:
            size = 0
        self.dimensions = (
            (-24, -24, 64, 64),
            (-40, -40, 96, 96),
            (-56, -56, 128, 128),
        )[size]


class SpriteImage_PathIceBlock(SLib.SpriteImage_StaticMultiple):  # 287
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False
        self.alpha = 0.8

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PathIceBlock', 'unused_path_ice_block.png')

    def dataChanged(self):
        width = (self.parent.spritedata[5] & 0xF) + 1
        height = (self.parent.spritedata[5] >> 4) + 1

        self.image = ImageCache['PathIceBlock'].scaled(width * 24, height * 24)

        super().dataChanged()


class SpriteImage_RollingBarrel(SLib.SpriteImage_Static):  # 288
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['RollingBarrel'],
            (2 / 1.5, -14 / 1.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RollingBarrel', 'barrel_rolling.png')


class SpriteImage_Box(SLib.SpriteImage_StaticMultiple):  # 289
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ShipKey', 'ship_key.png')
        SLib.loadIfNotInImageCache('5Coin', '5_coin.png')

        if 'YoshiFire' not in ImageCache:
            pix = QtGui.QPixmap(48, 24)
            pix.fill(Qt.GlobalColor.transparent)
            paint = QtGui.QPainter(pix)
            paint.drawPixmap(0, 0, ImageCache['BlockContents9'])
            paint.drawPixmap(24, 0, ImageCache['BlockContents3'])
            del paint
            ImageCache['YoshiFire'] = pix

        if 'Box00' in ImageCache:
            return
        for style, stylestr in ((0, 'wood'), (1, 'metal')):
            for size, sizestr in zip(range(4), ('small', 'wide', 'tall', 'big')):
                box = SLib.GetImage(f'box_{stylestr}_{sizestr}.png')
                if box is None:
                    continue

                ImageCache[f'Box{style}{size}'] = QtGui.QPixmap.fromImage(box)

                items = (
                    (12, 12, 'Coin',  ImageCache['BlockContents1']),
                    (12, 12, 'Mush',  ImageCache['BlockContents2']),
                    (12, 12, 'Fire',  ImageCache['BlockContents3']),
                    (12, 12, 'Prop',  ImageCache['BlockContents4']),
                    (12, 12, 'Peng',  ImageCache['BlockContents5']),
                    (12, 12, 'Mini',  ImageCache['BlockContents6']),
                    (12, 12, 'Star',  ImageCache['BlockContents7']),
                    (0,  12, 'EggF',  ImageCache['YoshiFire']),
                    (12, 12, '5Coin', ImageCache['5Coin']),
                    (12, 12, '1Up',   ImageCache['BlockContents11']),
                    (8,  6,  'Key',   ImageCache['ShipKey']),
                    (12, 12, 'Ice',   ImageCache['BlockContents15']),
                )
                for x, y, itemName, overlayImage in items:
                    newPix = QtGui.QPixmap(ImageCache[f'Box{style}{size}'])
                    painter = QtGui.QPainter(newPix)

                    sizeOffs = (
                        (0,  0),
                        (24, 0),
                        (0,  24),
                        (24, 24),
                    )
                    painter.drawPixmap(x + sizeOffs[size][0], y + sizeOffs[size][1], overlayImage)
                    del painter
                    ImageCache[f'Box{style}{size}{itemName}'] = newPix

    def dataChanged(self):

        style = self.parent.spritedata[4] & 1
        size = (self.parent.spritedata[5] >> 4) & 3
        item = self.parent.spritedata[5] & 0xF

        itemStr = ''
        if style != 1:
            itemNames = ('', 'Coin', 'Mush', 'Fire', 'Prop', 'Peng', 'Mini', 'Star',
                        'Mush', 'EggF', '5Coin', '1Up', 'Mush', 'Mush', 'Key', 'Ice')
            itemStr = itemNames[item]

        self.image = ImageCache[f'Box{style}{size}{itemStr}']

        super().dataChanged()


class SpriteImage_Parabeetle(SLib.SpriteImage_StaticMultiple):  # 291
    @staticmethod
    def loadImages():
        if 'ParabeetleRight' in ImageCache:
            return
        ImageCache['ParabeetleRight'] = SLib.GetPixmap('parabeetle_right.png')
        ImageCache['ParabeetleLeft'] = SLib.GetPixmap('parabeetle_left.png')
        ImageCache['ParabeetleMoreRight'] = SLib.GetPixmap('parabeetle_moreright.png')
        ImageCache['ParabeetleAtYou'] = SLib.GetPixmap('parabeetle_atyou.png')

    def dataChanged(self):
        direction = self.parent.spritedata[5] & 0xf
        self.yOffset = -8 / self.scale

        if direction == 0:  # right
            self.xOffset = -19 / self.scale
            self.image = ImageCache['ParabeetleRight']
        elif direction in [1, 14]:  # left
            self.xOffset = -14 / self.scale
            self.image = ImageCache['ParabeetleLeft']
        elif direction in [2, 4, 6, 8, 10]:  # more right
            self.xOffset = -14
            self.image = ImageCache['ParabeetleMoreRight']
        elif direction in [3, 5, 7, 9, 11, 12, 13, 15]:  # at you
            self.xOffset = -22
            self.image = ImageCache['ParabeetleAtYou']

        super().dataChanged()


class SpriteImage_HeavyParabeetle(SLib.SpriteImage_StaticMultiple):  # 292
    @staticmethod
    def loadImages():
        if 'HeavyParabeetleRight' in ImageCache:
            return
        ImageCache['HeavyParabeetleRight'] = SLib.GetPixmap('heavy_parabeetle_right.png')
        ImageCache['HeavyParabeetleLeft'] = SLib.GetPixmap('heavy_parabeetle_left.png')
        ImageCache['HeavyParabeetleMoreRight'] = SLib.GetPixmap('heavy_parabeetle_moreright.png')
        ImageCache['HeavyParabeetleAtYou'] = SLib.GetPixmap('heavy_parabeetle_atyou.png')

    def dataChanged(self):

        direction = self.parent.spritedata[5] & 0xf
        self.yOffset = -85 / self.scale

        if direction == 0:  # right
            self.xOffset = -58 / self.scale
            self.image = ImageCache['HeavyParabeetleRight']
        elif direction in [1, 14]:  # left
            self.xOffset = -58 / self.scale
            self.image = ImageCache['HeavyParabeetleLeft']
        elif direction in [2, 4, 6, 8, 10]:  # more right
            self.xOffset = -58 / self.scale
            self.image = ImageCache['HeavyParabeetleMoreRight']
        elif direction in [3, 5, 7, 9, 11, 12, 13, 15]:  # at you
            self.xOffset = -58
            self.image = ImageCache['HeavyParabeetleAtYou']

        super().dataChanged()


class SpriteImage_IceCube(SLib.SpriteImage_Static):  # 294
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['IceCube'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('IceCube', 'ice_cube.png')


class SpriteImage_NutPlatform(SLib.SpriteImage_StaticMultiple):  # 295
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('NutPlatform', 'nut_platform.png')

    def dataChanged(self):
        offsetUp = self.parent.spritedata[5] >> 4
        offsetRight = self.parent.spritedata[5] & 7

        if offsetUp == 0:
            self.yOffset = -8
        else:
            self.yOffset = 0

        self.xOffset = (
            -16,
            -8,
            0,
            8,
            16,
            24,
            32,
            40,
        )[offsetRight]

        self.image = ImageCache['NutPlatform']

        super().dataChanged()


class SpriteImage_MegaBuzzy(SLib.SpriteImage_StaticMultiple):  # 296
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (-43, -74)

    @staticmethod
    def loadImages():
        if 'MegaBuzzyR' in ImageCache:
            return
        ImageCache['MegaBuzzyR'] = SLib.GetPixmap('megabuzzy_right.png')
        ImageCache['MegaBuzzyL'] = SLib.GetPixmap('megabuzzy_left.png')
        SLib.loadIfNotInImageCache('MegaBuzzyF', 'megabuzzy_front.png')

    def dataChanged(self):

        direction = self.parent.spritedata[5] & 3
        if direction == 0 or direction > 2:
            self.image = ImageCache['MegaBuzzyR']
        elif direction == 1:
            self.image = ImageCache['MegaBuzzyL']
        elif direction == 2:
            self.image = ImageCache['MegaBuzzyF']

        super().dataChanged()


class SpriteImage_DragonCoaster(SLib.SpriteImage):  # 297
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False
        self.height = 22

    @staticmethod
    def loadImages():
        if 'DragonHead' in ImageCache:
            return
        ImageCache['DragonHead'] = SLib.GetPixmap('dragon_coaster_head.png')
        ImageCache['DragonBody'] = SLib.GetPixmap('dragon_coaster_body.png')
        ImageCache['DragonTail'] = SLib.GetPixmap('dragon_coaster_tail.png')

    def dataChanged(self):
        raw_size = self.parent.spritedata[5] & 7

        if raw_size == 0:
            self.width = 32
            self.xOffset = 0
        else:
            self.width = (raw_size * 32) + 32
            self.xOffset = 32 - self.width

    def paint(self, painter):
        raw_size = self.parent.spritedata[5] & 15

        if raw_size == 0 or raw_size == 8:
            # just the head
            painter.drawPixmap(0, 0, ImageCache['DragonHead'])
        elif raw_size == 1:
            # head and tail only
            painter.drawPixmap(48, 0, ImageCache['DragonHead'])
            painter.drawPixmap(0, 0, ImageCache['DragonTail'])
        else:
            painter.drawPixmap(int((self.width * self.scale) - 48), 0, ImageCache['DragonHead'])
            if raw_size > 1:
                painter.drawTiledPixmap(48, 0, int((self.width * self.scale) - 96), 24, ImageCache['DragonBody'])
            painter.drawPixmap(0, 0, ImageCache['DragonTail'])


class SpriteImage_LongCannon(SLib.SpriteImage_StaticMultiple):  # 298
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    @staticmethod
    def loadImages():
        # TODO: make LongCannonER and BLongCannonER
        if 'LongCannonFL' in ImageCache:
            return
        ImageCache['LongCannonFL'] = SLib.GetPixmap('cannon_front_left.png')
        ImageCache['LongCannonFR'] = SLib.GetPixmap('cannon_front_right.png')
        ImageCache['LongCannonM'] = SLib.GetPixmap('cannon_middle.png')
        ImageCache['LongCannonEL'] = SLib.GetPixmap('cannon_end_left.png')

        ImageCache['BLongCannonFL'] = SLib.GetPixmap('cannonbig_front_left.png')
        ImageCache['BLongCannonFR'] = SLib.GetPixmap('cannonbig_front_right.png')
        ImageCache['BLongCannonM'] = SLib.GetPixmap('cannonbig_middle.png')
        ImageCache['BLongCannonEL'] = SLib.GetPixmap('cannonbig_end_left.png')

        ImageCache['LongCannonFU'] = SLib.GetPixmap('cannon_front_up.png')
        ImageCache['BLongCannonFU'] = SLib.GetPixmap('cannonbig_front_up.png')

        ImageCache['LongCannonER'] = ImageCache['LongCannonEL']
        ImageCache['BLongCannonER'] = ImageCache['BLongCannonEL']
        #ImageCache['LongCannonER'] = SLib.GetPixmap('cannon_end_right.png')
        #ImageCache['BLongCannonER'] = SLib.GetPixmap('cannonbig_end_right.png')

    def dataChanged(self):
        super().dataChanged()

        raw_length = self.parent.spritedata[4] & 0xF
        self.dir = self.parent.spritedata[5] & 1
        self.big = self.parent.spritedata[5] & 0x10 != 0

        self.bugged = (self.parent.spritedata[5] & 2 == 2) and self.dir == 0

        if self.bugged:
            self.dir = 1

        if self.big:
            self.height = 32
            self.tilesize = 48
            self.width = 16 * (raw_length + 3)
            if self.dir == 0:
                self.numMiddle = raw_length - 2
                self.xOffset = 16 - self.width
            else:
                self.xOffset = 0
                self.numMiddle = raw_length - 1

            if self.bugged:
                self.xOffset = -8
                self.width += 8
        else:
            self.height = 16
            self.tilesize = 24
            self.numMiddle = raw_length
            self.width = 16 * (raw_length + 2)
            if self.dir == 0:
                self.xOffset = 12 - self.width
            else:
                self.xOffset = 4

            if self.bugged:
                self.xOffset = 0
                self.height += 8
                self.width -= 4

    def paint(self, painter):
        super().paint(painter)

        big_s = 'B' if self.big else ''

        middle = ImageCache[big_s + 'LongCannonM']
        solid = SLib.GetTile(1)
        if self.dir == 0: # right
            front = ImageCache[big_s + 'LongCannonFR']
            end = ImageCache[big_s + 'LongCannonEL']
        else:
            front = ImageCache[big_s + 'LongCannonFL']
            end = ImageCache[big_s + 'LongCannonER']

        # the front
        if self.bugged and self.big:
            front = ImageCache['BLongCannonFU']
            painter.drawPixmap(0, 0, front)
        elif self.bugged:
            front = ImageCache['LongCannonFU']
            painter.drawPixmap(0, 12, front)
        elif self.big and self.dir == 0:
            painter.drawPixmap(24 + 24 * self.numMiddle + self.tilesize, 0, front)
        elif self.dir == 0:
            painter.drawPixmap(24 * self.numMiddle + self.tilesize, 0, front)
        else:
            painter.drawPixmap(0, 0, front)

        # the middle
        if self.bugged and self.big:
            painter.drawTiledPixmap(self.tilesize, 0, self.numMiddle * 24 + 8, self.tilesize, middle)
        elif self.bugged:
            painter.drawTiledPixmap(self.tilesize, 12, self.numMiddle * 24 - 8, self.tilesize, middle)
        elif self.dir == 0 and self.big:
            painter.drawTiledPixmap(self.tilesize + 24, 0, self.numMiddle * 24, self.tilesize, middle)
        else:
            painter.drawTiledPixmap(self.tilesize, 0, self.numMiddle * 24, self.tilesize, middle)

        # the end
        if self.bugged and self.big:
            painter.drawPixmap(24 * self.numMiddle + self.tilesize + 8, 0, end)
        elif self.bugged:
            painter.drawPixmap(24 * self.numMiddle + self.tilesize - 8, 12, end)
        elif self.dir == 0 and self.big:
            painter.drawTiledPixmap(0, 0, 24, 48, solid)
            painter.drawPixmap(24, 0, end)
        elif self.dir == 0:
            painter.drawPixmap(0, 0, end)
        else:
            painter.drawPixmap(24 * self.numMiddle + self.tilesize, 0, end)


class SpriteImage_CannonMulti(SLib.SpriteImage_StaticMultiple):  # 299
    def __init__(self, parent):
        super().__init__(parent, 1.5)

    @staticmethod
    def loadImages():
        if 'CannonMultiU0' in ImageCache:
            return
        CannonUR = SLib.GetImage('cannon_multi_0.png')
        CannonUL = SLib.GetImage('cannon_multi_1.png')
        if CannonUR is None or CannonUL is None:
            return

        ImageCache['CannonMultiU0'] = QtGui.QPixmap.fromImage(CannonUR)
        ImageCache['CannonMultiU1'] = QtGui.QPixmap.fromImage(CannonUL)
        ImageCache['CannonMultiD0'] = QtGui.QPixmap.fromImage(CannonUR.mirrored(False, True))
        ImageCache['CannonMultiD1'] = QtGui.QPixmap.fromImage(CannonUL.mirrored(False, True))

    def dataChanged(self):
        left = self.parent.spritedata[5] & 1
        upsideDown = (self.parent.spritedata[5] >> 4) & 1

        if upsideDown:
            self.image = ImageCache[f'CannonMultiD{left}']
            self.offset = (-8, -1)
        else:
            self.image = ImageCache[f'CannonMultiU{left}']
            self.offset = (-8, -11)

        super().dataChanged()


class SpriteImage_RotCannon(SLib.SpriteImage_StaticMultiple):  # 300
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RotCannon', 'rot_cannon.png')
        SLib.loadIfNotInImageCache('RotCannonU', 'rot_cannon_u.png')

    def dataChanged(self):

        upsideDown = (self.parent.spritedata[5] >> 4) & 1
        if not upsideDown:
            self.image = ImageCache['RotCannon']
            self.offset = (-12, -29)
        else:
            self.image = ImageCache['RotCannonU']
            self.offset = (-12, 0)

        super().dataChanged()


class SpriteImage_RotCannonPipe(SLib.SpriteImage_StaticMultiple):  # 301
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RotCannonPipe', 'rot_cannon_pipe.png')
        SLib.loadIfNotInImageCache('RotCannonPipeU', 'rot_cannon_pipe_u.png')

    def dataChanged(self):

        upsideDown = (self.parent.spritedata[5] >> 4) & 1
        if not upsideDown:
            self.image = ImageCache['RotCannonPipe']
            self.offset = (-40, -74)
        else:
            self.image = ImageCache['RotCannonPipeU']
            self.offset = (-40, 0)

        super().dataChanged()


class SpriteImage_MontyMole(SLib.SpriteImage_StaticMultiple):  # 303
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Mole', 'monty_mole.png')
        SLib.loadIfNotInImageCache('MoleCave', 'monty_mole_hole.png')

    def dataChanged(self):

        notInCave = self.parent.spritedata[5] & 1
        if not notInCave:  # wow, that looks weird
            self.image = ImageCache['MoleCave']
            self.offset = (-6, -8 / self.scale)
        else:
            self.image = ImageCache['Mole']
            self.offset = (-2, -4)

        super().dataChanged()


class SpriteImage_RotFlameCannon(SLib.SpriteImage_StaticMultiple):  # 304
    @staticmethod
    def loadImages():
        if 'RotFlameCannon0' in ImageCache:
            return
        for i in range(5):
            originalImg = SLib.GetImage(f'rotating_flame_cannon_{i}.png')
            if originalImg is None:
                continue

            mirroredImg = QtGui.QPixmap.fromImage(originalImg.mirrored(False, True))
            ImageCache[f'RotFlameCannon{i}'] = QtGui.QPixmap.fromImage(originalImg)
            ImageCache[f'RotFlameCannonFlipped{i}'] = mirroredImg

    def dataChanged(self):

        orientation = self.parent.spritedata[5] >> 4
        length = self.parent.spritedata[5] & 15
        orientation = '' if orientation == 0 else 'Flipped'

        if length > 4:
            length = 0
        if not orientation:
            self.yOffset = -2
        else:
            self.yOffset = 0

        self.image = ImageCache[f'RotFlameCannon{orientation}{length}']

        super().dataChanged()


class SpriteImage_LightCircle(SLib.SpriteImage):  # 305
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        lightCircleAuxImage = SLib.AuxiliaryImage(parent, 128, 128)
        lightCircleAuxImage.image = ImageCache['LightCircle']
        lightCircleAuxImage.setPos(-60, -60)
        lightCircleAuxImage.hover = False
        lightCircleAuxImage.setIsBehindSprite(False)
        self.aux.append(lightCircleAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LightCircle', 'light_circle.png')


class SpriteImage_RotSpotlight(SLib.SpriteImage_StaticMultiple):  # 306
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (-22, -64)

    @staticmethod
    def loadImages():
        if 'RotSpotlight0' in ImageCache:
            return
        for i in range(16):
            ImageCache[f'RotSpotlight{i}'] = SLib.GetPixmap(f'rotational_spotlight_{i}.png')

    def dataChanged(self):

        angle = self.parent.spritedata[3] & 15
        self.image = ImageCache[f'RotSpotlight{angle}']

        super().dataChanged()


class SpriteImage_HammerBroPlatform(SpriteImage_HammerBroNormal):  # 308
    pass


class SpriteImage_SynchroFlameJet(SLib.SpriteImage_StaticMultiple):  # 309
    @staticmethod
    def loadImages():
        if 'SynchroFlameJetOnR' in ImageCache:
            return
        transform90 = QtGui.QTransform()
        transform270 = QtGui.QTransform()
        transform90.rotate(90)
        transform270.rotate(270)

        onImage = SLib.GetImage('synchro_flame_jet.png')
        offImage = SLib.GetImage('synchro_flame_jet_off.png')
        if onImage is None or offImage is None:
            return

        ImageCache['SynchroFlameJetOnR'] = QtGui.QPixmap.fromImage(onImage)
        ImageCache['SynchroFlameJetOnD'] = QtGui.QPixmap.fromImage(onImage.transformed(transform90))
        ImageCache['SynchroFlameJetOnL'] = QtGui.QPixmap.fromImage(onImage.mirrored(True, False))
        ImageCache['SynchroFlameJetOnU'] = QtGui.QPixmap.fromImage(
            onImage.transformed(transform270).mirrored(True, False))
        ImageCache['SynchroFlameJetOffR'] = QtGui.QPixmap.fromImage(offImage)
        ImageCache['SynchroFlameJetOffD'] = QtGui.QPixmap.fromImage(offImage.transformed(transform90))
        ImageCache['SynchroFlameJetOffL'] = QtGui.QPixmap.fromImage(offImage.mirrored(True, False))
        ImageCache['SynchroFlameJetOffU'] = QtGui.QPixmap.fromImage(
            offImage.transformed(transform270).mirrored(True, False))

    def dataChanged(self):
        mode = self.parent.spritedata[4] & 1
        direction = self.parent.spritedata[5] & 3

        mode = 'Off' if mode else 'On'
        self.offset = (
            (0, 0),
            (-96, 0),
            (0, -96),
            (0, 0),
        )[direction]
        directionstr = 'RLUD'[direction]

        self.image = ImageCache[f'SynchroFlameJet{mode}{directionstr}']

        super().dataChanged()


class SpriteImage_ArrowSign(SLib.SpriteImage_StaticMultiple):  # 310
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (-8, -16)

    @staticmethod
    def loadImages():
        if 'ArrowSign0' in ImageCache:
            return
        for i in range(8):
            ImageCache[f'ArrowSign{i}'] = SLib.GetPixmap(f'arrow_sign_{i}.png')

    def dataChanged(self):
        direction = self.parent.spritedata[5] & 0xF
        if direction > 7:
            direction = 0

        self.image = ImageCache[f'ArrowSign{direction}']
        super().dataChanged()


class SpriteImage_MegaIcicle(SLib.SpriteImage_Static):  # 311
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MegaIcicle'],
            (-24, -3),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MegaIcicle', 'mega_icicle.png')


class SpriteImage_BubbleGen(SLib.SpriteImage):  # 314

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BubbleGenEffect', 'bubble_gen.png')

    def dataChanged(self):
        scene = self.parent.scene()
        if scene is not None:
            scene.update()

    def positionChanged(self):
        scene = self.parent.scene()
        if scene is not None:
            scene.update()

    def realViewZone(self, painter, zoneRect):

        # Constants (change these if you want)
        bubbleFrequency = .01
        bubbleEccentricityX = 16
        bubbleEccentricityY = 48

        size = self.parent.spritedata[5] & 0xF
        if size > 3:
            return

        Image = ImageCache['BubbleGenEffect']

        if size == 0:
            pct = 50.0
        elif size == 1:
            pct = 60.0
        elif size == 2:
            pct = 80.0
        else:
            pct = 70.0
        Image = Image.scaledToWidth(int(Image.width() * pct / 100))

        distanceFromTop = (self.parent.objy * self.scale) - zoneRect.topLeft().y()
        rndGen = random.Random()
        rndGen.seed(distanceFromTop + self.parent.objx)  # looks ridiculous without this

        numOfBubbles = int(distanceFromTop * bubbleFrequency)
        for num in range(numOfBubbles):
            xmod = (rndGen.random() * 2 * bubbleEccentricityX) - bubbleEccentricityX
            ymod = (rndGen.random() * 2 * bubbleEccentricityY) - bubbleEccentricityY
            x = ((self.parent.objx * self.scale) - zoneRect.topLeft().x()) + xmod + 12 - (Image.width() / 2.0)
            y = ((num * 1.0 / numOfBubbles) * distanceFromTop) + ymod
            if not (0 < y < self.parent.objy * self.scale):
                continue
            painter.drawPixmap(int(x), int(y), Image)


class SpriteImage_Bolt(SLib.SpriteImage_Static):  # 315
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Bolt'],
            (2 / 1.5, 0),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Bolt', 'bolt.png')


class SpriteImage_BoltBox(SLib.SpriteImage):  # 316
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'BoltBoxTL' in ImageCache:
            return
        ImageCache['BoltBoxTL'] = SLib.GetPixmap('boltbox_tl.png')
        ImageCache['BoltBoxT'] = SLib.GetPixmap('boltbox_t.png')
        ImageCache['BoltBoxTR'] = SLib.GetPixmap('boltbox_tr.png')
        ImageCache['BoltBoxL'] = SLib.GetPixmap('boltbox_l.png')
        ImageCache['BoltBoxM'] = SLib.GetPixmap('boltbox_m.png')
        ImageCache['BoltBoxR'] = SLib.GetPixmap('boltbox_r.png')
        ImageCache['BoltBoxBL'] = SLib.GetPixmap('boltbox_bl.png')
        ImageCache['BoltBoxB'] = SLib.GetPixmap('boltbox_b.png')
        ImageCache['BoltBoxBR'] = SLib.GetPixmap('boltbox_br.png')

    def dataChanged(self):
        size = self.parent.spritedata[5]
        self.width = (size & 0xF) * 16 + 32
        self.height = ((size & 0xF0) >> 4) * 16 + 32

    def paint(self, painter):
        xsize = int(self.width * self.scale)
        ysize = int(self.height * self.scale)

        painter.drawPixmap(0, 0, ImageCache['BoltBoxTL'])
        painter.drawTiledPixmap(24, 0, xsize - 48, 24, ImageCache['BoltBoxT'])
        painter.drawPixmap(xsize - 24, 0, ImageCache['BoltBoxTR'])

        painter.drawTiledPixmap(0, 24, 24, ysize - 48, ImageCache['BoltBoxL'])
        painter.drawTiledPixmap(24, 24, xsize - 48, ysize - 48, ImageCache['BoltBoxM'])
        painter.drawTiledPixmap(xsize - 24, 24, 24, ysize - 48, ImageCache['BoltBoxR'])

        painter.drawPixmap(0, ysize - 24, ImageCache['BoltBoxBL'])
        painter.drawTiledPixmap(24, ysize - 24, xsize - 48, 24, ImageCache['BoltBoxB'])
        painter.drawPixmap(xsize - 24, ysize - 24, ImageCache['BoltBoxBR'])


class SpriteImage_BoxGenerator(SLib.SpriteImage_StaticMultiple):  # 318
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.yOffset = -64

        boxAuxImage = SLib.AuxiliaryImage(parent, 96, 48)
        boxAuxImage.setPos(0, 64)
        boxAuxImage.alpha = 0.5
        boxAuxImage.hover = True
        self.aux.append(boxAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BoxGenerator', 'box_generator.png')

        SLib.loadIfNotInImageCache('Box01', 'box_wood_wide.png')
        SLib.loadIfNotInImageCache('Box11', 'box_metal_wide.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        boxType = self.parent.spritedata[4] & 1

        if boxType == 0:
            typeStr = 'Box01'
        else:
            typeStr = 'Box11'

        self.aux[0].image = ImageCache[typeStr]

        self.image = ImageCache['BoxGenerator']

        super().dataChanged()


class SpriteImage_UnusedWiimoteDoor(SpriteImage_UnusedGiantDoor):  # 319
    pass


class SpriteImage_UnusedSlidingWiimoteDoor(SpriteImage_UnusedGiantDoor):  # 320
    pass


class SpriteImage_ArrowBlock(SLib.SpriteImage_StaticMultiple):  # 321
    @staticmethod
    def loadImages():
        if 'ArrowBlock0' in ImageCache:
            return
        ImageCache['ArrowBlock0'] = SLib.GetPixmap('arrow_block_up.png')
        ImageCache['ArrowBlock1'] = SLib.GetPixmap('arrow_block_down.png')
        ImageCache['ArrowBlock2'] = SLib.GetPixmap('arrow_block_left.png')
        ImageCache['ArrowBlock3'] = SLib.GetPixmap('arrow_block_right.png')

    def dataChanged(self):
        direction = self.parent.spritedata[5] & 3
        self.image = ImageCache[f'ArrowBlock{direction}']

        super().dataChanged()


class SpriteImage_BooCircle(SLib.SpriteImage):  # 323
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.BooAuxImage = QtGui.QPixmap(1024, 1024)
        self.BooAuxImage.fill(Qt.GlobalColor.transparent)
        booAuxImage = SLib.AuxiliaryImage(parent, 1024, 1024)
        booAuxImage.image = self.BooAuxImage
        offsetX = ImageCache['Boo1'].width() / 4
        offsetY = ImageCache['Boo1'].height() / 4
        booAuxImage.setPos(-512 + offsetX, -512 + offsetY)
        booAuxImage.hover = False
        self.aux.append(booAuxImage)

    @staticmethod
    def loadImages():
        if 'Boo2' in ImageCache:
            return
        ImageCache['Boo1'] = SLib.GetPixmap('boo1.png')
        ImageCache['Boo2'] = SLib.GetPixmap('boo2.png')
        ImageCache['Boo3'] = SLib.GetPixmap('boo3.png')
        ImageCache['Boo4'] = SLib.GetPixmap('boo4.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        # Constants (change these to fine-tune the boo positions)
        radiusMultiplier = 24  # pixels between boos per distance value
        radiusConstant = 24  # add to all radius values
        opacity = 0.5

        # Read the data
        outrad = self.parent.spritedata[2] & 15
        inrad = self.parent.spritedata[3] >> 4
        ghostnum = 1 + (self.parent.spritedata[3] & 15)
        differentRads = inrad != outrad

        # Give up if the data is invalid
        if inrad > outrad:
            null = QtGui.QPixmap(2, 2)
            null.fill(Qt.GlobalColor.transparent)
            self.aux[0].image = null
            return

        # Create a pixmap
        pix = QtGui.QPixmap(1024, 1024)
        pix.fill(Qt.GlobalColor.transparent)
        paint = QtGui.QPainter(pix)
        paint.setOpacity(opacity)

        # Paint each boo
        for i in range(ghostnum):
            # Find the angle at which to place the ghost from the center
            MissingGhostWeight = 0.75 - (1 / ghostnum)  # approximate
            angle = math.radians(-360 * i / (ghostnum + MissingGhostWeight)) + 89.6

            # Since the origin of the boo img is in the top left, account for that
            offsetX = ImageCache['Boo1'].width() / 2
            offsetY = (ImageCache['Boo1'].height() / 2) + 16  # the circle is not centered

            # Pick a pixmap
            boo = ImageCache[f'Boo{1 if i == 0 else ((i - 1) % 3) + 2}']  # 1  2 3 4  2 3 4  2 3 4 ...

            # Find the abs pos, and paint the ghost at its inner position
            x = math.sin(angle) * ((inrad * radiusMultiplier) + radiusConstant) - offsetX
            y = -(math.cos(angle) * ((inrad * radiusMultiplier) + radiusConstant)) - offsetY
            paint.drawPixmap(int(x + 512), int(y + 512), boo)

            # Paint it at its outer position if it has one
            if differentRads:
                x = math.sin(angle) * ((outrad * radiusMultiplier) + radiusConstant) - offsetX
                y = -(math.cos(angle) * ((outrad * radiusMultiplier) + radiusConstant)) - offsetY
                paint.drawPixmap(int(x + 512), int(y + 512), boo)

        # Finish it
        paint = None
        self.aux[0].image = pix


class SpriteImage_GhostHouseStand(SLib.SpriteImage_Static):  # 325
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GhostHouseStand'],
            (8, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GhostHouseStand', 'ghost_house_stand.png')


class SpriteImage_KingBill(SLib.SpriteImage):  # 326
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        kingBillAuxPath = SLib.AuxiliaryPainterPath(parent, QtGui.QPainterPath(), 24, 24)
        kingBillAuxPath.setSize(24 * 17, 24 * 17)
        self.aux.append(kingBillAuxPath)

        self.paths = []
        for direction in range(4):

            # This has to be within the loop because the
            # following commands transpose them
            PointsRects = (  # These form a LEFT-FACING bullet
                QtCore.QPointF(192, -180 + 180),
                QtCore.QRectF(0, -180 + 180, 384, 384),
                QtCore.QPointF(192 + 72, 204 + 180),
                QtCore.QPointF(192 + 72 + 6, 204 - 24 + 180),
                QtCore.QPointF(192 + 72 + 42, 204 - 24 + 180),
                QtCore.QPointF(192 + 72 + 48, 204 + 180),
                QtCore.QPointF(192 + 72 + 96, 204 + 180),
                QtCore.QPointF(192 + 72 + 96 + 6, 204 - 6 + 180),
                QtCore.QPointF(192 + 72 + 96 + 6, -180 + 6 + 180),
                QtCore.QPointF(192 + 72 + 96, -180 + 180),
                QtCore.QPointF(192 + 72 + 48, -180 + 180),
                QtCore.QPointF(192 + 72 + 42, -180 + 24 + 180),
                QtCore.QPointF(192 + 72 + 6, -180 + 24 + 180),
                QtCore.QPointF(192 + 72, -180 + 180),
            )

            arc = 'LR'
            for thing in PointsRects:  # translate each point to flip the image
                if direction == 0:  # faces left
                    arc = 'LR'
                elif direction == 1:  # faces right
                    arc = 'LR'
                    if isinstance(thing, QtCore.QPointF):
                        thing.setX(408 - thing.x())
                    else:
                        thing.setRect(408 - thing.x(), thing.y(), -thing.width(), thing.height())
                elif direction == 2:  # faces down
                    arc = 'UD'
                    if isinstance(thing, QtCore.QPointF):
                        x = thing.y()
                        y = 408 - thing.x()
                        thing.setX(x)
                        thing.setY(y)
                    else:
                        x = thing.y()
                        y = 408 - thing.x()
                        thing.setRect(x, y, thing.height(), -thing.width())
                else:  # faces up
                    arc = 'UD'
                    if isinstance(thing, QtCore.QPointF):
                        x = thing.y()
                        y = thing.x()
                        thing.setX(x)
                        thing.setY(y)
                    else:
                        x = thing.y()
                        y = thing.x()
                        thing.setRect(x, y, thing.height(), thing.width())

            PainterPath = QtGui.QPainterPath()
            PainterPath.moveTo(PointsRects[0])
            if arc == 'LR':
                PainterPath.arcTo(PointsRects[1], 90, 180)
            else:
                PainterPath.arcTo(PointsRects[1], 180, -180)
            for point in PointsRects[2:]:
                PainterPath.lineTo(point)
            PainterPath.closeSubpath()
            self.paths.append(PainterPath)

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryPainterPath):
            return

        direction = self.parent.spritedata[5] & 3

        self.aux[0].setPath(self.paths[direction])

        newx, newy = (
            (0, (-8 * 24) + 12),
            ((-24 * 16), (-8 * 24) + 12),
            ((-24 * 10), (-24 * 16)),
            ((-24 * 5), 0),
        )[direction]
        self.aux[0].setPos(newx, newy)

        super().dataChanged()


class SpriteImage_LinePlatformBolt(SLib.SpriteImage_Static):  # 327
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
        )

        self.dimensions = (0, -16, 112, 32)

    @staticmethod
    def loadImages():
        if 'LinePlatformBoltLeft' in ImageCache:
            return

        ImageCache['LinePlatformBoltLeft'] = SLib.GetPixmap('line_platform_with_bolt_left.png')
        ImageCache['LinePlatformBoltCenter'] = SLib.GetPixmap('line_platform_with_bolt_center.png')
        ImageCache['LinePlatformBoltRight'] = SLib.GetPixmap('line_platform_with_bolt_right.png')
        SLib.loadIfNotInImageCache('Bolt', 'bolt.png')

    def dataChanged(self):
        pass

    def paint(self, painter):
        super().paint(painter)

        painter.drawPixmap(62, 0, ImageCache['Bolt'])
        painter.drawPixmap(0, 24, ImageCache['LinePlatformBoltLeft'])
        painter.drawTiledPixmap(24, 24, 120, 24, ImageCache['LinePlatformBoltCenter'])
        painter.drawPixmap(144, 24, ImageCache['LinePlatformBoltRight'])


class SpriteImage_BubbleCannon(SLib.SpriteImage_StaticMultiple):  # 328
    @staticmethod
    def loadImages():
        if 'BubbleCannon0' in ImageCache:
            return
        ImageCache['BubbleCannon0'] = SLib.GetPixmap('bubble_cannon_small.png')
        ImageCache['BubbleCannon1'] = SLib.GetPixmap('bubble_cannon_big.png')

    def dataChanged(self):
        size = self.parent.spritedata[5] & 1
        self.image = ImageCache[f'BubbleCannon{size}']
        self.offset = (
            (-17, -15),
            (-36, -31),
        )[size]

        super().dataChanged()


class SpriteImage_RopeLadder(SLib.SpriteImage_StaticMultiple):  # 330
    @staticmethod
    def loadImages():
        if 'RopeLadder0' in ImageCache:
            return
        ImageCache['RopeLadder0'] = SLib.GetPixmap('ropeladder_0.png')
        ImageCache['RopeLadder1'] = SLib.GetPixmap('ropeladder_1.png')
        ImageCache['RopeLadder2'] = SLib.GetPixmap('ropeladder_2.png')

    def dataChanged(self):

        size = self.parent.spritedata[5]
        if size > 2:
            size = 0

        self.image = ImageCache[f'RopeLadder{size}']
        self.offset = (-3, -2)

        super().dataChanged()


class SpriteImage_DishPlatform(SLib.SpriteImage_StaticMultiple):  # 331
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)
        self.spritebox.shown = True

        self.aux.append(SLib.AuxiliaryImage(parent, 304, 195))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('DishPlatform0', 'dish_platform_short.png')
        SLib.loadIfNotInImageCache('DishPlatform1', 'dish_platform_long.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        posY = -12

        size = self.parent.spritedata[4] & 15
        if size == 0:
            posX = -215
            width = 454
        else:
            size = 1
            posX = -311
            width = 646

        self.aux[0].image = ImageCache[f'DishPlatform{size}']
        self.aux[0].setSize(width, 195, posX, posY)

        super().dataChanged()


class SpriteImage_PlayerBlockPlatform(SLib.SpriteImage_Static):  # 333
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PlayerBlockPlatform'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PlayerBlockPlatform', 'player_block_platform.png')


class SpriteImage_CheepGiant(SLib.SpriteImage):  # 334
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.aux.append(SLib.AuxiliaryTrackObject(self.parent, 24, 24, SLib.AuxiliaryTrackObject.Horizontal))

    @staticmethod
    def loadImages():
        if 'CheepGiantRedLeft' in ImageCache:
            return
        ImageCache['CheepGiantRedLeft'] = SLib.GetPixmap('cheep_giant_red.png')
        ImageCache['CheepGiantRedAtYou'] = SLib.GetPixmap('cheep_giant_red_atyou.png')
        ImageCache['CheepGiantGreen'] = SLib.GetPixmap('cheep_giant_green.png')
        ImageCache['CheepGiantYellow'] = SLib.GetPixmap('cheep_giant_yellow.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        type = self.parent.spritedata[5] & 0xF
        if type in (1, 7):
            self.image = ImageCache['CheepGiantGreen']
        elif type == 8:
            self.image = ImageCache['CheepGiantYellow']
        elif type == 5:
            self.image = ImageCache['CheepGiantRedAtYou']
        else:
            self.image = ImageCache['CheepGiantRedLeft']
        self.size = (self.image.width() / self.scale, self.image.height() / self.scale)
        self.xOffset = 0 if type != 5 else -8

        if type == 3:
            distance = ((self.parent.spritedata[3] & 0xF) + 1) * 16
            self.aux[0].setSize((distance * 2) + 16, 16)
            self.aux[0].setPos(-distance * self.scale, 8)
        else:
            self.aux[0].setSize(0, 24)

    def paint(self, painter):
        if self.image is None:
            return

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_CheepSchool(SLib.SpriteImage_Static):  # 335
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = True

        # Make 4 auxiliaries for our formation Cheeps
        self.aux.append(SLib.AuxiliaryImage(parent, 26, 24))
        self.aux.append(SLib.AuxiliaryImage(parent, 26, 24))
        self.aux.append(SLib.AuxiliaryImage(parent, 26, 24))
        self.aux.append(SLib.AuxiliaryImage(parent, 26, 24))

    @staticmethod
    def loadImages():
        if 'CheepRedLeft' in ImageCache:
            return
        ImageCache['CheepRedLeft'] = SLib.GetPixmap('cheep_red.png')

    def dataChanged(self):
        formation = self.parent.spritedata[4] & 0xF
        shape = self.parent.spritedata[5] & 0xF
        noPreview = formation == 0 or formation > 3

        for aux in self.aux:
            if not isinstance(aux, SLib.AuxiliaryImage):
                continue

            aux.image = ImageCache['CheepRedLeft']
            aux.setIsBehindSprite(False)
            aux.hover = False
            # Hide them if its random or an invalid ID
            aux.alpha = 0.0 if noPreview else 1.0
        if noPreview:
            return

        shape = min(shape, 2)

        positions = [
        ( # Shape 0
            # Aux 0   # Aux 1   # Aux 2   # Aux 3
            (), # Dummy space for random option
            ((16, 36), (32, 8), (28, 64), (48, 32)),
            ((16, 8), (32, 36), (48, 4), (64, 39)),
            ((16, 36), (32, 8), (48, 40), (64, 12)),
        ), ( # Shape 1
            (),
            ((8, 20), (36, 8), (64, 18), (92, 3)),
            ((8, 18), (36, 4), (64, 8), (92, 20)),
            ((8, 5), (36, 20), (64, 18), (92, 8)),
        ), ( # Shape 2
            (),
            ((8, 8), (24, 36), (5, 64), (20, 92)),
            ((20, 8), (13, 36), (8, 64), (24, 92)),
            ((8, 8), (28, 36), (24, 64), (4, 92)),
        )]

        for idx, aux in enumerate(self.aux):
            if not isinstance(aux, SLib.AuxiliaryImage):
                continue

            aux.setPos((positions[shape][formation][idx][0]-8) * self.scale, (positions[shape][formation][idx][1]-8) * self.scale)
        super().dataChanged()


class SpriteImage_WendyKoopa(SLib.SpriteImage_Static):  # 336
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['WendyKoopa'],
            (-23, -23),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('WendyKoopa', 'Wendy_Koopa.png')


class SpriteImage_IggyKoopa(SLib.SpriteImage_Static):  # 337
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['IggyKoopa'],
            (-17, -46),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('IggyKoopa', 'Iggy_Koopa.png')


# Copied and edited from Miyamoto, credit to mrbengtsson for original code
class SpriteImage_MovingBulletBillLauncher(SLib.SpriteImage):  # 338
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BBLauncherT', 'bullet_launcher_top.png')
        SLib.loadIfNotInImageCache('BBLauncherM', 'bullet_launcher_middle.png')


    def dataChanged(self):
        self.image = None
        self.xOffset = 0
        self.width = 16

        self.cannonHeight = (self.parent.spritedata[5] & 0xF0) >> 4
        self.cannonHeightTwo = self.parent.spritedata[5] & 0xF

        if self.cannonHeight >= self.cannonHeightTwo:
            self.height = (self.cannonHeight + 2) * 16
            self.yOffset = -(self.cannonHeight + 1) * 16
        else:
            self.height = (self.cannonHeightTwo + 2) * 16
            self.yOffset = -(self.cannonHeightTwo + 1) * 16

    def paint(self, painter):
        if self.cannonHeightTwo > self.cannonHeight:
            painter.drawPixmap(0, 0, 24, 48, ImageCache['BBLauncherT'])
            painter.drawTiledPixmap(0, 48, 24, 24 * self.cannonHeightTwo, ImageCache['BBLauncherM'])

            painter.setOpacity(0.5)
            painter.drawPixmap(0, 24 * (self.cannonHeightTwo - self.cannonHeight), 24, 48, ImageCache['BBLauncherT'])
            painter.drawTiledPixmap(0, 24 * (self.cannonHeightTwo - self.cannonHeight + 2), 24, 48 * self.cannonHeight, ImageCache['BBLauncherM'])
            painter.setOpacity(1)
        else:
            if self.cannonHeightTwo < self.cannonHeight: # No need to draw both if they're at the same height
                painter.setOpacity(0.5)
                painter.drawPixmap(0, 0, 24, 48, ImageCache['BBLauncherT'])
                painter.drawTiledPixmap(0, 48, 24, 24 * self.cannonHeight, ImageCache['BBLauncherM'])
                painter.setOpacity(1)

            painter.drawPixmap(0, 24 * (self.cannonHeight - self.cannonHeightTwo), 24, 48, ImageCache['BBLauncherT'])
            painter.drawTiledPixmap(0, 24 * (self.cannonHeight - self.cannonHeightTwo + 2), 24, 48 * self.cannonHeight, ImageCache['BBLauncherM'])


class SpriteImage_Pipe_MovingUp(SpriteImage_Pipe):  # 339
    def dataChanged(self):
        self.length1 = (self.parent.spritedata[5] >> 4) + 2
        self.length2 = (self.parent.spritedata[5] & 0xF) + 2
        self.color = (
            'Green', 'Red', 'Yellow', 'Blue',
        )[self.parent.spritedata[3] & 3]

        super().dataChanged()


class SpriteImage_LemmyKoopa(SLib.SpriteImage_Static):  # 340
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LemmyKoopa'],
            (-16, -53),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LemmyKoopa', 'Lemmy_Koopa.png')


class SpriteImage_BigShell(SLib.SpriteImage_StaticMultiple):  # 341
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (-149 / self.scale, -217 / self.scale)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BigShell', 'bigshell_green.png')
        SLib.loadIfNotInImageCache('BigShellGrass', 'bigshell_green_grass.png')
        SLib.loadIfNotInImageCache('BigShellInside', 'bigshell_inside.png')

    def dataChanged(self):
        style = self.parent.spritedata[5] & 1

        if style == 0:
            self.image = ImageCache['BigShellGrass']
        else:
            self.image = ImageCache['BigShell']

        super().dataChanged()

    def paint(self, painter):
        if globals_.Layer0Shown and self.image is not None:
            painter.drawPixmap(0, 0, self.image.width(), self.image.height(), self.image)
        else:
            painter.drawPixmap(0, 0, 322, 248, ImageCache['BigShellInside'])


class SpriteImage_Muncher(SLib.SpriteImage_StaticMultiple):  # 342
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Muncher', 'muncher.png')
        SLib.loadIfNotInImageCache('MuncherF', 'muncher_frozen.png')

    def dataChanged(self):

        frozen = self.parent.spritedata[5] & 1
        if frozen == 1:
            self.image = ImageCache['MuncherF']
            self.offset = (0, 0)
        else:
            self.image = ImageCache['Muncher']
            self.offset = (0, -1)

        super().dataChanged()


class SpriteImage_Fuzzy(SLib.SpriteImage_StaticMultiple):  # 343
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Fuzzy', 'fuzzy.png')
        SLib.loadIfNotInImageCache('FuzzyGiant', 'fuzzy_giant.png')

    def dataChanged(self):
        giant = self.parent.spritedata[4] & 1

        self.image = ImageCache['FuzzyGiant'] if giant else ImageCache['Fuzzy']
        self.offset = (-18, -18) if giant else (-7, -7)

        super().dataChanged()


class SpriteImage_MortonKoopa(SLib.SpriteImage_Static):  # 344
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MortonKoopa'],
            (-17, -34),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MortonKoopa', 'Morton_Koopa.png')


class SpriteImage_ChainHolder(SLib.SpriteImage_Static):  # 345
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ChainHolder'],
            (0, -12)
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ChainHolder', 'chain_holder.png')


class SpriteImage_HangingChainPlatform(SLib.SpriteImage_StaticMultiple):  # 346
    @staticmethod
    def loadImages():
        if 'HangingChainPlatform0' in ImageCache:
            return
        ImageCache['HangingChainPlatform0'] = SLib.GetPixmap('hanging_chain_platform_small.png')
        ImageCache['HangingChainPlatform1'] = SLib.GetPixmap('hanging_chain_platform_medium.png')
        ImageCache['HangingChainPlatform2'] = SLib.GetPixmap('hanging_chain_platform_large.png')

    def dataChanged(self):
        size = (self.parent.spritedata[4] & 3) % 3
        self.offset = (
            (-26, -12),
            (-42, -12),
            (-58, -12),
        )[size]
        self.image = ImageCache[f'HangingChainPlatform{size}']

        super().dataChanged()


class SpriteImage_RoyKoopa(SLib.SpriteImage_Static):  # 347
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['RoyKoopa'],
            (-27, -24)
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RoyKoopa', 'Roy_Koopa.png')


class SpriteImage_LudwigVonKoopa(SLib.SpriteImage_Static):  # 348
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LudwigVonKoopa'],
            (-20, -30),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LudwigVonKoopa', 'Ludwig_Von_Koopa.png')


class SpriteImage_MortonKoopaCastleBoss(SLib.SpriteImage):  # 349
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        mortonKoopaAuxImage = SLib.AuxiliaryImage(parent, 552, 408)
        mortonKoopaAuxImage.image = ImageCache['MortonKoopaCastleBoss']
        mortonKoopaAuxImage.setPos(48, 0)
        self.aux.append(mortonKoopaAuxImage)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 0, 288))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MortonKoopaCastleBoss', 'morton_castle_boss.png')


class SpriteImage_RockyWrench(SLib.SpriteImage_Static):  # 352
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['RockyWrench'],
            (-2, -41),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RockyWrench', 'rocky_wrench.png')


class SpriteImage_Pipe_MovingDown(SpriteImage_Pipe):  # 353
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.direction = 'D'

    def dataChanged(self):
        self.length1 = (self.parent.spritedata[5] >> 4) + 2
        self.length2 = (self.parent.spritedata[5] & 0xF) + 2
        self.color = (
            'Green', 'Red', 'Yellow', 'Blue',
        )[self.parent.spritedata[3] & 3]

        super().dataChanged()


class SpriteImage_BrownTowerBlockTwoWayLine(SpriteImage_BrownTowerBlock):  # 354
    pass



class SpriteImage_RollingHillWith1Pipe(SpriteImage_RollingHillWithPipe):  # 355
    pass


class SpriteImage_BrownTowerBlockNormal(SpriteImage_BrownTowerBlock):  # 356
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal))

    def dataChanged(self):
        super().dataChanged()
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        # now set up the track
        direction = self.parent.spritedata[2] & 3
        distance = (self.parent.spritedata[4] & 0xF0) >> 4

        if direction <= 1:  # horizontal
            self.aux[0].direction = 1
            self.aux[0].setSize(self.width + (distance * 16), self.height)
        else:  # vertical
            self.aux[0].direction = 2
            self.aux[0].setSize(self.width, self.height + (distance * 16))

        if (direction in (0, 3)) or (direction not in (1, 2)):  # right, down
            self.aux[0].setPos(0, 0)
        elif direction == 1:  # left
            self.aux[0].setPos(-distance * 24, 0)
        elif direction == 2:  # up
            self.aux[0].setPos(0, -distance * 24)


class SpriteImage_Fruit(SLib.SpriteImage_StaticMultiple):  # 357
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Fruit', 'fruit.png')
        SLib.loadIfNotInImageCache('FruitCookie', 'fruit_cookie.png')

    def dataChanged(self):

        style = self.parent.spritedata[5] & 1
        if style == 0:
            self.image = ImageCache['Fruit']
        else:
            self.image = ImageCache['FruitCookie']

        super().dataChanged()


class SpriteImage_LavaParticles(SpriteImage_LiquidOrFog):  # 358
    @staticmethod
    def loadImages():
        if 'LavaParticlesA' in ImageCache:
            return
        ImageCache['LavaParticlesA'] = SLib.GetPixmap('lava_particles_a.png')
        ImageCache['LavaParticlesB'] = SLib.GetPixmap('lava_particles_b.png')
        ImageCache['LavaParticlesC'] = SLib.GetPixmap('lava_particles_c.png')

    def dataChanged(self):
        type = (self.parent.spritedata[5] & 0xF) % 3
        self.mid = (
            ImageCache['LavaParticlesA'],
            ImageCache['LavaParticlesB'],
            ImageCache['LavaParticlesC'],
        )[type]

        super().dataChanged()


class SpriteImage_WallLantern(SLib.SpriteImage):  # 359
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        wallLanternAuxImage = SLib.AuxiliaryImage(parent, 128, 128)
        wallLanternAuxImage.image = ImageCache['WallLanternAux']
        wallLanternAuxImage.setPos(-48, -48)
        wallLanternAuxImage.hover = False
        self.aux.append(wallLanternAuxImage)

        self.image = ImageCache['WallLantern']
        self.yOffset = 8

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('WallLantern', 'wall_lantern.png')
        SLib.loadIfNotInImageCache('WallLanternAux', 'wall_lantern_aux.png')

    def paint(self, painter):
        if self.image is None:
            return

        painter.drawPixmap(0, 0, self.image)


class SpriteImage_RollingHillWith8Pipes(SpriteImage_RollingHillWithPipe):  # 360
    pass


class SpriteImage_CrystalBlock(SLib.SpriteImage_StaticMultiple):  # 361
    @staticmethod
    def loadImages():
        if 'CrystalBlock0' in ImageCache:
            return
        for size in range(3):
            ImageCache[f'CrystalBlock{size}'] = SLib.GetPixmap(f'crystal_block_{size}.png')

    def dataChanged(self):
        size = self.parent.spritedata[4] & 3

        if size == 0:
            self.offset = (-7 / self.scale, -10 / self.scale)
        elif size == 1:
            self.offset = (-8, -8 / self.scale)
        else:
            self.offset = (-10 / self.scale, -11 / self.scale)
            size = 2

        self.image = ImageCache[f'CrystalBlock{size}']

        super().dataChanged()


class SpriteImage_ColoredBox(SLib.SpriteImage):  # 362
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False
        self.offset = (-1 / self.scale, -1 / self.scale)

    @staticmethod
    def loadImages():
        if 'CBox0TL' in ImageCache:
            return
        for color in range(4):
            for direction in ('TL', 'T', 'TR', 'L', 'M', 'R', 'BL', 'B', 'BR'):
                ImageCache[f'CBox{color}{direction}'] = SLib.GetPixmap(f'cbox_{direction}_{color}.png')

    def dataChanged(self):
        self.color = (self.parent.spritedata[3] >> 4) & 3

        size = self.parent.spritedata[4]
        width = size >> 4
        height = size & 0xF

        self.width = ((width + 3) * 16) + (2 / self.scale)
        self.height = ((height + 3) * 16) + (2 / self.scale)

    def paint(self, painter):
        prefix = f'CBox{self.color}'
        xsize = int(self.width * self.scale)
        ysize = int(self.height * self.scale)

        painter.drawPixmap(0, 0, ImageCache[prefix + 'TL'])
        painter.drawPixmap(xsize - 25, 0, ImageCache[prefix + 'TR'])
        painter.drawPixmap(0, ysize - 25, ImageCache[prefix + 'BL'])
        painter.drawPixmap(xsize - 25, ysize - 25, ImageCache[prefix + 'BR'])

        painter.drawTiledPixmap(25, 1, xsize - 50, 24, ImageCache[prefix + 'T'])
        painter.drawTiledPixmap(25, ysize - 25, xsize - 50, 24, ImageCache[prefix + 'B'])
        painter.drawTiledPixmap(1, 25, 24, ysize - 50, ImageCache[prefix + 'L'])
        painter.drawTiledPixmap(xsize - 25, 25, 24, ysize - 50, ImageCache[prefix + 'R'])

        painter.drawTiledPixmap(25, 25, xsize - 50, ysize - 50, ImageCache[prefix + 'M'])


class SpriteImage_RoyKoopaCastleBoss(SLib.SpriteImage):  # 364
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        royKoopaAuxImage = SLib.AuxiliaryImage(parent, 528, 384)
        royKoopaAuxImage.image = ImageCache['RoyKoopaCastleBoss']
        royKoopaAuxImage.setPos(72, -96)
        self.aux.append(royKoopaAuxImage)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 24, 312))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('RoyKoopaCastleBoss', 'roy_castle_boss.png')


class SpriteImage_LudwigVonKoopaCastleBoss(SLib.SpriteImage):  # 365
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        ludwigVonKoopaAuxImage = SLib.AuxiliaryImage(parent, 720, 840)
        ludwigVonKoopaAuxImage.image = ImageCache['LudwigVonKoopaCastleBoss']
        ludwigVonKoopaAuxImage.setPos(-24, -360)
        self.aux.append(ludwigVonKoopaAuxImage)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 24, 288))
        rect2AuxImage = SLib.AuxiliaryRectOutline(parent, 528, 24, 72, 264)
        rect2AuxImage.fillFlag = False
        self.aux.append(rect2AuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LudwigVonKoopaCastleBoss', 'ludwig_castle_boss.png')


class SpriteImage_CubeKinokoRot(SLib.SpriteImage_StaticMultiple):  # 366
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CubeKinokoG', 'cube_kinoko_g.png')
        SLib.loadIfNotInImageCache('CubeKinokoR', 'cube_kinoko_r.png')

    def dataChanged(self):

        style = self.parent.spritedata[4] & 1
        if style == 0:
            self.image = ImageCache['CubeKinokoR']
        else:
            self.image = ImageCache['CubeKinokoG']

        super().dataChanged()


class SpriteImage_CubeKinokoLine(SLib.SpriteImage_Static):  # 367
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['CubeKinokoP'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CubeKinokoP', 'cube_kinoko_p.png')


class SpriteImage_FlashRaft(SLib.SpriteImage_StaticMultiple):  # 368
    def __init__(self, parent):
        super().__init__( parent, 1.5, )

        self.dimensions = (-5 / self.scale, 0, 322 / self.scale, 36)

        flashRaftLampAuxImage = SLib.AuxiliaryImage(parent, 132, 120)
        flashRaftLampAuxImage.image = ImageCache['FlashlightLamp']
        flashRaftLampAuxImage.setPos(-33, -120)
        self.aux.append(flashRaftLampAuxImage)
        flashRaftAuxImage = SLib.AuxiliaryImage(parent, 344, 87)
        flashRaftAuxImage.image = ImageCache['FlashlightRaft']
        flashRaftAuxImage.setPos(-11, -28)
        self.aux.append(flashRaftAuxImage)

        pathNodeAuxRect = SLib.AuxiliaryRectOutline(parent, 24, 24, 144, 30)
        pathNodeAuxRect.setIsBehindSprite(False)
        self.aux.append(pathNodeAuxRect)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('FlashlightRaft', 'flashraft.png')
        SLib.loadIfNotInImageCache('FlashlightLamp', 'flashraft_light.png')

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryImage)
            or not isinstance(self.aux[1], SLib.AuxiliaryImage)
            or not isinstance(self.aux[2], SLib.AuxiliaryRectOutline)
        ):
            return

        pathcontrolled = self.parent.spritedata[5] & 1
        midway = (self.parent.spritedata[5] >> 4) & 1

        self.aux[2].setSize(24, 24, 161, 24) if pathcontrolled else self.aux[2].setSize(0, 0)

        if midway:
            self.aux[0].alpha = 0.5
            self.aux[1].alpha = 0.5
        else:
            self.aux[0].alpha = 1
            self.aux[1].alpha = 1


class SpriteImage_SlidingPenguin(SLib.SpriteImage_StaticMultiple):  # 369
    @staticmethod
    def loadImages():
        if 'PenguinL' in ImageCache:
            return
        penguin = SLib.GetImage('sliding_penguin.png')
        if penguin is None:
            return

        ImageCache['PenguinL'] = QtGui.QPixmap.fromImage(penguin)
        ImageCache['PenguinR'] = QtGui.QPixmap.fromImage(penguin.mirrored(True, False))

    def dataChanged(self):

        direction = self.parent.spritedata[5] & 1
        if direction == 0:
            self.image = ImageCache['PenguinL']
        else:
            self.image = ImageCache['PenguinR']

        super().dataChanged()


class SpriteImage_CloudBlock(SLib.SpriteImage_Static):  # 370
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['CloudBlock'],
            (-4, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CloudBlock', 'cloud_block.png')


class SpriteImage_RollingHillCoin(SpriteImage_SpecialCoin):  # 371
    pass


class SpriteImage_IggyKoopaCastleBoss(SLib.SpriteImage):  # 372
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)
        iggyKoopaAuxImage = SLib.AuxiliaryImage(parent, 240, 288)
        iggyKoopaAuxImage.image = ImageCache['IggyKoopaCastleBoss']
        iggyKoopaAuxImage.setSize(240, 288, 360, 48)
        self.aux.append(iggyKoopaAuxImage)

        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 24, 312))

        arenaOutline = SLib.AuxiliaryRectOutline(parent, 528, 264, 72, 24)
        arenaOutline.fillFlag = False
        self.aux.append(arenaOutline)

        w = SLib.OutlinePen.widthF() if SLib.OutlinePen else 1
        centerPlatformOutline = SLib.AuxiliaryRectOutline(parent, 336 + w, 24 + w, int(168 - w / 2), int(144 - w / 2))
        centerPlatformOutline.fillFlag = False
        self.aux.append(centerPlatformOutline)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('IggyKoopaCastleBoss', 'iggy_castle_boss.png')


class SpriteImage_RaftWater(SpriteImage_LiquidOrFog):  # 373
    def __init__(self, parent):
        super().__init__(parent)

        self.crest = ImageCache['RaftWaterCrest']
        self.mid = ImageCache['RaftWater']

        self.top = self.parent.objy
        self.drawCrest = True

    @staticmethod
    def loadImages():
        if 'RaftWaterCrest' in ImageCache:
            return
        ImageCache['RaftWater'] = SLib.GetPixmap('liquid_water.png')
        ImageCache['RaftWaterCrest'] = SLib.GetPixmap('liquid_water_crest.png')

    def positionChanged(self):
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_SnowWind(SpriteImage_LiquidOrFog):  # 374
    def __init__(self, parent):
        super().__init__(parent)
        self.mid = ImageCache['SnowEffect']

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SnowEffect', 'snow.png')

    def paintZone(self):
        # For now, we only paint snow
        return self.parent.spritedata[5] == 0 and self.zoneId != -1


class SpriteImage_WendyKoopaCastleBoss(SLib.SpriteImage):  # 375
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        wendyKoopaAuxImage = SLib.AuxiliaryImage(parent, 648, 528)
        wendyKoopaAuxImage.image = ImageCache['WendyKoopaCastleBoss']
        wendyKoopaAuxImage.setPos(0, -120)
        self.aux.append(wendyKoopaAuxImage)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 0, 288))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('WendyKoopaCastleBoss', 'wendy_castle_boss.png')


class SpriteImage_MovingFence(SLib.SpriteImage):  # 376
    def __init__(self, parent, scale=1.5):
        super().__init__(parent, scale)
        self.spritebox.shown = False
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal))

    @staticmethod
    def loadImages():
        if 'MovingFence0' in ImageCache:
            return
        for shape in range(4):
            ImageCache[f'MovingFence{shape}'] = SLib.GetPixmap(f'moving_fence_{shape}.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        self.shape = (self.parent.spritedata[4] >> 4) & 3
        direction = self.parent.spritedata[5] & 1
        distance = (self.parent.spritedata[5] & 0xF0) >> 4

        self.size = (
            (64, 64),
            (64, 128),
            (64, 224),
            (192, 64)
        )[self.shape]

        self.xOffset = -self.size[0] / 2
        self.yOffset = -self.size[1] / 2

        if distance == 0:
            self.aux[0].setSize(0, 0)
        elif direction == 1: # horizontal
            self.aux[0].direction = 1
            self.aux[0].setSize((distance * 32) + self.width, 16)
            self.aux[0].setPos(-distance * 24, (self.height * 0.75) - 12)
        else: # vertical
            self.aux[0].direction = 2
            self.aux[0].setSize(16, (distance * 32) + self.height)
            self.aux[0].setPos((self.width * 0.75) - 12, -distance * 24)

    def paint(self, painter):
        painter.drawPixmap(0, 0, ImageCache[f'MovingFence{self.shape}'])


class SpriteImage_Pipe_Up(SpriteImage_PipeStationary):  # 377
    def dataChanged(self):
        self.length = (self.parent.spritedata[5] & 0xF) + 2
        super().dataChanged()


class SpriteImage_Pipe_Down(SpriteImage_PipeStationary):  # 378
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.direction = 'D'

    def dataChanged(self):
        self.length = (self.parent.spritedata[5] & 0xF) + 2
        super().dataChanged()


class SpriteImage_Pipe_Right(SpriteImage_PipeStationary):  # 379
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.direction = 'R'

    def dataChanged(self):
        self.length = (self.parent.spritedata[5] & 0xF) + 2
        super().dataChanged()


class SpriteImage_Pipe_Left(SpriteImage_PipeStationary):  # 380
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.direction = 'L'

    def dataChanged(self):
        self.length = (self.parent.spritedata[5] & 0xF) + 2
        super().dataChanged()


class SpriteImage_LemmyKoopaCastleBoss(SLib.SpriteImage):  # 381
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        lemmyKoopaAuxImage = SLib.AuxiliaryImage(parent, 552, 216)
        lemmyKoopaAuxImage.image = ImageCache['LemmyKoopaCastleBoss']
        lemmyKoopaAuxImage.setPos(48, 168)
        self.aux.append(lemmyKoopaAuxImage)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, 0, 312))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LemmyKoopaCastleBoss', 'lemmy_castle_boss.png')


class SpriteImage_ScrewMushroomNoBolt(SpriteImage_ScrewMushroom):  # 382
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.hasBolt = False


class SpriteImage_KamekController(SLib.SpriteImage):  # 383
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)
        kamekAuxImage = SLib.AuxiliaryImage(parent, 1272, 360)
        kamekAuxImage.image = ImageCache['KamekController']
        kamekAuxImage.setPos(-144, 48)
        self.aux.append(kamekAuxImage)
        arenaOutline = SLib.AuxiliaryRectOutline(parent, 1154, 360, 0, 48)
        arenaOutline.fillFlag = False
        self.aux.append(arenaOutline)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('KamekController', 'boss_controller_kamek.png')


class SpriteImage_PipeCooliganGenerator(SLib.SpriteImage):  # 384
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.size = (16, 32)
        self.spritebox.yOffset = -16


class SpriteImage_IceBlock(SLib.SpriteImage_StaticMultiple):  # 385
    @staticmethod
    def loadImages():
        if 'IceBlock00' in ImageCache:
            return
        for i in range(4):
            for j in range(4):
                ImageCache[f'IceBlock{i}{j}'] = SLib.GetPixmap(f'iceblock{i}{j}.png')

    def dataChanged(self):

        size = self.parent.spritedata[5]
        height = (size & 0x30) >> 4
        width = size & 3

        self.image = ImageCache[f'IceBlock{width}{height}']
        self.xOffset = width * -4
        self.yOffset = height * -8

        super().dataChanged()


class SpriteImage_PowBlock(SLib.SpriteImage_Static):  # 386
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['POW']
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('POW', 'pow.png')


class SpriteImage_Bush(SLib.SpriteImage_StaticMultiple):  # 387
    def __init__(self, parent):
        # this sprite image should actually show behind layer 1...
        super().__init__(parent, 1.5)
        self.parent.setZValue(24999)

    @staticmethod
    def loadImages():
        if 'Bush00' in ImageCache:
            return
        for typenum, typestr in enumerate(('green', 'yellowish')):
            for sizenum, sizestr in enumerate(('small', 'med', 'large', 'xlarge')):
                ImageCache[f'Bush{typenum}{sizenum}'] = SLib.GetPixmap(f'bush_{typestr}_{sizestr}.png')

    def dataChanged(self):

        props = self.parent.spritedata[5]
        style = (props >> 4) & 1
        size = props & 3

        self.offset = (
            (-22, -25),
            (-30, -44),
            (-40, -60),
            (-53, -78),
        )[size]

        self.image = ImageCache[f'Bush{style}{size}']

        super().dataChanged()


class SpriteImage_Barrel(SLib.SpriteImage_Static):  # 388
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Barrel'],
            (-4, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Barrel', 'barrel.png')


class SpriteImage_StarCoinBoltControlled(SpriteImage_StarCoin):  # 389
    pass


class SpriteImage_BoltControlledCoin(SpriteImage_SpecialCoin):  # 390
    pass


class SpriteImage_GlowBlock(SLib.SpriteImage):  # 391
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        glowBlockAuxImage = SLib.AuxiliaryImage(parent, 46, 46)
        glowBlockAuxImage.image = ImageCache['GlowBlock']
        glowBlockAuxImage.setPos(-11, -11)
        self.aux.append(glowBlockAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GlowBlock', 'glow_block.png')


class SpriteImage_PropellerBlock(SLib.SpriteImage_Static):  # 393
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PropellerBlock'],
            (-3, -6),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PropellerBlock', 'propeller_block.png')


class SpriteImage_LemmyBall(SLib.SpriteImage_Static):  # 394
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LemmyBall'],
            (-6, 0),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LemmyBall', 'lemmyball.png')


class SpriteImage_SpinyCheep(SLib.SpriteImage_StaticMultiple):  # 395
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.yOffset = -8 / self.scale

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpinyCheep', 'cheep_spiny.png')
        SLib.loadIfNotInImageCache('SpinyCheepRight', 'cheep_spiny_right.png')

    def dataChanged(self):
        super().dataChanged()
        # It can face right if set to chase players, but not when forced to face left
        chasePly = self.parent.spritedata[5] & 0xF
        forceLeft = (self.parent.spritedata[2] >> 4) & 8

        if chasePly and not forceLeft:
            self.image = ImageCache['SpinyCheepRight']
            self.xOffset = -2
        else:
            self.image = ImageCache['SpinyCheep']
            self.xOffset = -2 / self.scale


class SpriteImage_MoveWhenOn(SLib.SpriteImage):  # 396
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'MoveWhenOnL' in ImageCache:
            return
        ImageCache['MoveWhenOnL'] = SLib.GetPixmap('mwo_left.png')
        ImageCache['MoveWhenOnM'] = SLib.GetPixmap('mwo_middle.png')
        ImageCache['MoveWhenOnR'] = SLib.GetPixmap('mwo_right.png')
        ImageCache['MoveWhenOnC'] = SLib.GetPixmap('mwo_circle.png')
        ImageCache['MoveWhenOnCEmpty'] = SLib.GetPixmap('mwo_circle_empty.png')

    def dataChanged(self):
        # get width
        self.raw_size = self.parent.spritedata[5] & 0xF
        if self.raw_size == 0:
            self.xOffset = -16
            self.width = 32
        elif self.raw_size == 1:
            self.width = 16
        else:
            self.xOffset = -2 / self.scale
            self.width = self.raw_size * 16 + 4

        self.height = 28 / self.scale
        self.yOffset = -2 / self.scale

    def paint(self, painter):
        if self.raw_size == 0:
            # hack for the glitchy version
            painter.drawPixmap(0, 2, ImageCache['MoveWhenOnR'])
            painter.drawPixmap(24, 2, ImageCache['MoveWhenOnL'])
        elif self.raw_size == 1:
            painter.drawPixmap(0, 2, ImageCache['MoveWhenOnM'])
        else:
            painter.drawPixmap(0, 2, ImageCache['MoveWhenOnL'])
            if self.raw_size > 2:
                painter.drawTiledPixmap(26, 2, (self.raw_size - 2) * 24, 24, ImageCache['MoveWhenOnM'])
            painter.drawPixmap(int((self.width * self.scale) - 28), 2, ImageCache['MoveWhenOnR'])

        center = int((self.width / 2) * self.scale)
        painter.drawPixmap(center - 15, 0, ImageCache['MoveWhenOnCEmpty'])


class SpriteImage_GhostHouseBox(SLib.SpriteImage):  # 397
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'GHBoxTL' in ImageCache:
            return
        for direction in ('TL', 'T', 'TR', 'L', 'M', 'R', 'BL', 'B', 'BR'):
            ImageCache[f'GHBox{direction}'] = SLib.GetPixmap(f'ghbox_{direction}.png')

    def dataChanged(self):
        height = self.parent.spritedata[4] >> 4
        width = self.parent.spritedata[5] & 15

        self.width = (width + 2) * 16
        self.height = (height + 2) * 16

    def paint(self, painter):
        prefix = 'GHBox'
        xsize = int(self.width * self.scale)
        ysize = int(self.height * self.scale)

        # Corners
        painter.drawPixmap(0, 0, ImageCache[prefix + 'TL'])
        painter.drawPixmap(xsize - 24, 0, ImageCache[prefix + 'TR'])
        painter.drawPixmap(0, ysize - 24, ImageCache[prefix + 'BL'])
        painter.drawPixmap(xsize - 24, ysize - 24, ImageCache[prefix + 'BR'])

        # Edges
        painter.drawTiledPixmap(24, 0, xsize - 48, 24, ImageCache[prefix + 'T'])
        painter.drawTiledPixmap(24, ysize - 24, xsize - 48, 24, ImageCache[prefix + 'B'])
        painter.drawTiledPixmap(0, 24, 24, ysize - 48, ImageCache[prefix + 'L'])
        painter.drawTiledPixmap(xsize - 24, 24, 24, ysize - 48, ImageCache[prefix + 'R'])

        # Middle
        painter.drawTiledPixmap(24, 24, xsize - 48, ysize - 48, ImageCache[prefix + 'M'])


class SpriteImage_LongSkewerRight(SpriteImage_LongSkewer):  # 398
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'right'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 1296, 16, SLib.AuxiliaryTrackObject.Horizontal))
        self.aux.append(SLib.AuxiliaryImage(parent, 2021, 99))

        self.dimensions = (-112, 0, 128, 66) # 6 mid sections + end section


class SpriteImage_LongSkewerLeft(SpriteImage_LongSkewer):  # 400
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'left'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 1296, 16, SLib.AuxiliaryTrackObject.Horizontal))
        self.aux.append(SLib.AuxiliaryImage(parent, 2021, 99))

        self.dimensions = (0, 0, 128, 66)


class SpriteImage_MassiveSkewerDown(SpriteImage_MassiveSkewer):  # 401
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'down'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 80, SLib.AuxiliaryTrackObject.Vertical))
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 240, 2664, 4, 2944))
        self.aux.append(SLib.AuxiliaryImage(parent, 248, 3016))

class SpriteImage_LineQBlock(SpriteImage_Block):  # 402
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49
        self.twelveIsMushroom = True


class SpriteImage_LineBrickBlock(SpriteImage_Block):  # 403
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48


class SpriteImage_MassiveSkewerUp(SpriteImage_MassiveSkewer):  # 404
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.dir = 'up'
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 80, SLib.AuxiliaryTrackObject.Vertical))
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 240, 2664, 4, -2592))
        self.aux.append(SLib.AuxiliaryImage(parent, 248, 3016))


class SpriteImage_BowserJr2ndController(SLib.SpriteImage):  # 405
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        bowserJr2ndAuxImage = SLib.AuxiliaryImage(parent, 672, 384)
        bowserJr2ndAuxImage.image = ImageCache['BowserJr2ndController']
        bowserJr2ndAuxImage.setPos(-504, -336)
        self.aux.append(bowserJr2ndAuxImage)

        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, -504, -312))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BowserJr2ndController', 'boss_controller_bowserjr_2.png')


class SpriteImage_BowserJr3rdController(SLib.SpriteImage):  # 406
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        bowserJr3rdAuxImage = SLib.AuxiliaryImage(parent, 672, 372)
        bowserJr3rdAuxImage.image = ImageCache['BowserJr3rdController']
        bowserJr3rdAuxImage.setPos(-324, -192)
        self.aux.append(bowserJr3rdAuxImage)

        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24, -324, -192))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BowserJr3rdController', 'boss_controller_bowserjr_3.png')


class SpriteImage_BossControllerCastleBoss(SLib.SpriteImage):  # 407
    def __init__(self, parent):
        super().__init__(parent)

        self.parent.setZValue(24999)

        shutterDoor1AuxImage = SLib.AuxiliaryImage(parent, 48, 96)
        shutterDoor1AuxImage.image = ImageCache['ShutterDoor']
        shutterDoor2AuxImage = SLib.AuxiliaryImage(parent, 48, 96)
        shutterDoor2AuxImage.image = ImageCache['ShutterDoor']
        shutterDoor2AuxImage.alpha = 0.375
        shutterDoor3AuxImage = SLib.AuxiliaryImage(parent, 48, 96)
        shutterDoor3AuxImage.image = ImageCache['ShutterDoor']
        shutterDoor4AuxImage = SLib.AuxiliaryImage(parent, 48, 96)
        shutterDoor4AuxImage.image = ImageCache['ShutterDoor']
        shutterDoor4AuxImage.alpha = 0.375

        self.aux.append(shutterDoor1AuxImage)
        self.aux.append(shutterDoor2AuxImage)
        self.aux.append(shutterDoor3AuxImage)
        self.aux.append(shutterDoor4AuxImage)

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryImage)
            or not isinstance(self.aux[1], SLib.AuxiliaryImage)
            or not isinstance(self.aux[2], SLib.AuxiliaryImage)
            or not isinstance(self.aux[3], SLib.AuxiliaryImage)
        ):
            return
        boss = (self.parent.spritedata[5] & 0xF) % 7

        self.aux[0].setPos(*(
                (0, -216),
                (0, -216),
                (0, -216),
                (0, -216),
                (0, -216),
                (0, -240),
                (0, -216)
        )[boss])
        self.aux[1].setPos(self.aux[0].x(), self.aux[0].y() + 96)
        self.aux[2].setPos(*(
                (576, -120),
                (576, -120),
                (600, -120),
                (576, -120),
                (576, -120),
                (600, -120),
                (576, -487)
            )[boss])
        self.aux[3].setPos(self.aux[2].x(), self.aux[2].y() - 96)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ShutterDoor', 'shutter_door.png')


class SpriteImage_ToadHouseBalloonUnused(SpriteImage_ToadHouseBalloon):  # 411
    def dataChanged(self):
        super().dataChanged()
        if self.image is None:
            return

        self.livesNum = (self.parent.spritedata[4] >> 4) & 3

        self.yOffset = 8 - (self.image.height() / 3)


class SpriteImage_ToadHouseBalloonUsed(SpriteImage_ToadHouseBalloon):  # 412
    def dataChanged(self):
        self.livesNum = (self.parent.spritedata[4] >> 4) & 3
        self.hasHandle = not ((self.parent.spritedata[5] >> 4) & 1)
        shiftPos = self.parent.spritedata[3] & 1
        posAdj = 8 if shiftPos else 0

        super().dataChanged()

        self.xOffset = -13 + posAdj
        if self.hasHandle:
            self.yOffset = 12 - posAdj
        elif self.image is not None:
            self.yOffset = 16 - (self.image.height() / 3) - posAdj


class SpriteImage_WendyRing(SLib.SpriteImage_Static):  # 413
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['WendyRing'],
            (-4, 4),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('WendyRing', 'wendy_ring.png')


class SpriteImage_Gabon(SLib.SpriteImage_StaticMultiple):  # 414
    @staticmethod
    def loadImages():
        if 'GabonLeft' in ImageCache:
            return
        gabon = SLib.GetImage('gabon.png')
        if gabon is None:
            return

        ImageCache['GabonLeft'] = QtGui.QPixmap.fromImage(gabon)
        ImageCache['GabonRight'] = QtGui.QPixmap.fromImage(gabon.mirrored(True, False))
        SLib.loadIfNotInImageCache('GabonSpike', 'gabon_spike.png')

    def dataChanged(self):
        throwdir = self.parent.spritedata[5] & 1
        facing = self.parent.spritedata[4] & 1

        if throwdir == 0:
            self.image = ImageCache['GabonSpike']
            self.offset = (-7, -31) #-11, -47
        else:
            self.image = (
                ImageCache['GabonLeft'],
                ImageCache['GabonRight'],
            )[facing]
            self.offset = (-8, -33) #-12, -50

        super().dataChanged()


class SpriteImage_BetaLarryKoopa(SLib.SpriteImage_Static):  # 415
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LarryKoopaBeta'],
            (-13, -22.5),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LarryKoopaBeta', 'Larry_Koopa_Unused.png')


class SpriteImage_InvisibleOneUp(SLib.SpriteImage_Static):  # 416
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['InvisibleOneUp'],
            (3, 5),
        )
        self.alpha = 0.65

    @staticmethod
    def loadImages():
        if 'InvisibleOneUp' in ImageCache:
            return
        ImageCache['InvisibleOneUp'] = ImageCache['BlockContents11'].scaled(16, 16)


class SpriteImage_SpinjumpCoin(SLib.SpriteImage_Static):  # 417
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SpecialCoin'],
        )
        self.alpha = 0.55


class SpriteImage_BanzaiGen(SLib.SpriteImage_Static):  # 418
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['BanzaiGen'],
            (-56 / 1.5, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BanzaiGen', 'banzai_bill_gen.png')


class SpriteImage_Bowser(SLib.SpriteImage_Static):  # 419
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Bowser'],
            (-35, -70),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Bowser', 'bowser.png')


class SpriteImage_GiantGlowBlock(SLib.SpriteImage):  # 420
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        self.aux.append(SLib.AuxiliaryImage(parent, 100, 100))
        self.size = (32, 32)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GiantGlowBlockOn', 'giant_glow_block.png')
        SLib.loadIfNotInImageCache('GiantGlowBlockOff', 'giant_glow_block_off.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        type = self.parent.spritedata[4] >> 4
        if type == 0:
            self.aux[0].image = ImageCache['GiantGlowBlockOn']
            self.aux[0].setSize(100, 100, -23, -23)
        else:
            self.aux[0].image = ImageCache['GiantGlowBlockOff']
            self.aux[0].setSize(48, 48)


class SpriteImage_UnusedGhostDoor(SLib.SpriteImage_Static):  # 421
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['GhostDoorU'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GhostDoorU', 'ghost_door.png')


class SpriteImage_ToadQBlock(SpriteImage_Block):  # 422
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49
        self.contentsOverride = 16


class SpriteImage_ToadBrickBlock(SpriteImage_Block):  # 423
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 48
        self.contentsOverride = 16


class SpriteImage_PalmTree(SLib.SpriteImage_StaticMultiple):  # 424
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.xOffset = -24

    @staticmethod
    def loadImages():
        if 'PalmTree0' in ImageCache:
            return
        for i in range(8):
            ImageCache[f'PalmTree{i}'] = SLib.GetPixmap(f'palmtree_{i}.png')

    def dataChanged(self):

        size = self.parent.spritedata[5] & 7
        self.image = ImageCache[f'PalmTree{size}']
        self.yOffset = 16 - (self.image.height() / self.scale)

        super().dataChanged()


class SpriteImage_Jellybeam(SLib.SpriteImage_Static):  # 425
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Jellybeam'],
            (-13 / 1.5, -11 / 1.5),
        )

        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Vertical))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Jellybeam', 'jellybeam.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        distance = self.parent.spritedata[5] & 3
        self.aux[0].setSize(16, (distance * 32) + 118)
        self.aux[0].setPos(self.width * 0.75 - 12, self.height * 0.75 - 16)

        super().dataChanged()


class SpriteImage_Kamek(SLib.SpriteImage_Static):  # 427
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Kamek'],
            (-19, -15),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Kamek', 'kamek.png')


class SpriteImage_MGPanel(SLib.SpriteImage_Static):  # 428
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MGPanel'],
            (-4, -8),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MGPanel', 'minigame_flip_panel.png')


class SpriteImage_BowserController(SLib.SpriteImage):  # 431
    def __init__(self, parent):
        super().__init__(parent)

        bowserShutterDoor1AuxImage = SLib.AuxiliaryImage(parent, 48, 144)
        bowserShutterDoor1AuxImage.image = ImageCache['BowserShutterDoor']
        bowserShutterDoor1AuxImage.setPos(1250, -288)
        self.aux.append(bowserShutterDoor1AuxImage)

        bowserShutterDoor2AuxImage = SLib.AuxiliaryImage(parent, 48, 144)
        bowserShutterDoor2AuxImage.image = ImageCache['BowserShutterDoor']
        bowserShutterDoor2AuxImage.setPos(1250, -144)
        bowserShutterDoor2AuxImage.alpha = 0.5
        self.aux.append(bowserShutterDoor2AuxImage)


        arenaOutline = SLib.AuxiliaryRectOutline(parent, 768, 408, 1248, -336)
        arenaOutline.fillFlag = False
        self.aux.append(arenaOutline)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BowserShutterDoor', 'bowser_shutter_door.png')


class SpriteImage_Toad(SLib.SpriteImage_Static):  # 432
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Toad'],
            (8, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Toad', 'toad.png')


class SpriteImage_FloatingQBlock(SpriteImage_Block):  # 433
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.tilenum = 49
        self.is_water_block = True

        self.contentsNybble = 5
        self.twelveIsMushroom = True


class SpriteImage_WarpCannon(SLib.SpriteImage_StaticMultiple):  # 434
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.offset = (5, -25)

    @staticmethod
    def loadImages():
        if 'Warp0' in ImageCache:
            return
        ImageCache['Warp0'] = SLib.GetPixmap('warp_w5.png')
        ImageCache['Warp1'] = SLib.GetPixmap('warp_w6.png')
        ImageCache['Warp2'] = SLib.GetPixmap('warp_w8.png')

    def dataChanged(self):

        dest = self.parent.spritedata[5] & 3
        if dest == 3:
            dest = 0
        self.image = ImageCache[f'Warp{dest}']

        super().dataChanged()


class SpriteImage_GhostFog(SpriteImage_LiquidOrFog):  # 435
    def __init__(self, parent):
        super().__init__(parent)
        self.mid = ImageCache['GhostFog']
        self.top = self.parent.objy

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('GhostFog', 'fog_ghost.png')

    def dataChanged(self):
        self.locId = self.parent.spritedata[5] & 0x7F
        super().dataChanged()

    def positionChanged(self):
        # This sprite's cutoff works a bit differently. The effect is always
        # fixed to the top of the zone, but only the part below the sprite image
        # is rendered.
        # BUG: This is not recreated.
        self.top = self.parent.objy
        super().positionChanged()


class SpriteImage_PurplePole(SLib.SpriteImage):  # 437
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'VertPole' in ImageCache:
            return
        ImageCache['VertPoleTop'] = SLib.GetPixmap('purple_pole_top.png')
        ImageCache['VertPole'] = SLib.GetPixmap('purple_pole_middle.png')
        ImageCache['VertPoleBottom'] = SLib.GetPixmap('purple_pole_bottom.png')

    def dataChanged(self):
        length = self.parent.spritedata[5]
        self.height = (length + 3) * 16

    def paint(self, painter):
        painter.drawPixmap(0, 0, ImageCache['VertPoleTop'])
        painter.drawTiledPixmap(0, 24, 24, int(self.height * self.scale - 48), ImageCache['VertPole'])
        painter.drawPixmap(0, int(self.height * self.scale - 24), ImageCache['VertPoleBottom'])


class SpriteImage_ShapeBlocks(SLib.SpriteImage_StaticMultiple):  # 438
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)
        self.spritebox.shown = True

        self.aux.append(SLib.AuxiliaryImage(parent, 360, 360))

    @staticmethod
    def loadImages():
        if 'ShapeBlock0' in ImageCache:
            return

        for i in range(5):
            ImageCache[f'ShapeBlock{i}'] = SLib.GetPixmap(f'shape_block_{i}.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        type = (self.parent.spritedata[4] & 15) % 5

        offsets = (
            (-112, -112),
            (-112, -112),
            (-97, -81),
            (-80, -96),
            (-112, -112),
        )
        sizes = (
            (360, 360),
            (360, 360),
            (312, 264),
            (264, 312),
            (360, 360),
        )

        self.aux[0].image = ImageCache[f'ShapeBlock{type}']
        self.aux[0].setSize(sizes[type][0], sizes[type][1], offsets[type][0] * self.scale, offsets[type][1] * self.scale)

        super().dataChanged()


class SpriteImage_CagePeachFake(SLib.SpriteImage_Static):  # 439
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['CagePeachFake'],
            (-18, -106),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CagePeachFake', 'cage_peach_fake.png')


class SpriteImage_HorizontalRope(SLib.SpriteImage):  # 440
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('HorzRope', 'horizontal_rope_middle.png')
        SLib.loadIfNotInImageCache('HorzRopeEnd', 'horizontal_rope_end.png')

    def dataChanged(self):
        length = self.parent.spritedata[5]
        self.width = (length + 3) * 16

    def paint(self, painter):
        endpiece = ImageCache['HorzRopeEnd']
        painter.drawPixmap(0, 0, endpiece)
        painter.drawTiledPixmap(24, 0, int(self.width * self.scale - 48), 24, ImageCache['HorzRope'])
        painter.drawPixmap(int(self.width * self.scale - 24), 0, endpiece)


class SpriteImage_MushroomPlatform(SLib.SpriteImage):  # 441
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'RedShroomL' in ImageCache:
            return
        ImageCache['RedShroomL'] = SLib.GetPixmap('red_mushroom_left.png')
        ImageCache['RedShroomM'] = SLib.GetPixmap('red_mushroom_middle.png')
        ImageCache['RedShroomR'] = SLib.GetPixmap('red_mushroom_right.png')
        ImageCache['GreenShroomL'] = SLib.GetPixmap('green_mushroom_left.png')
        ImageCache['GreenShroomM'] = SLib.GetPixmap('green_mushroom_middle.png')
        ImageCache['GreenShroomR'] = SLib.GetPixmap('green_mushroom_right.png')
        ImageCache['BlueShroomL'] = SLib.GetPixmap('blue_mushroom_left.png')
        ImageCache['BlueShroomM'] = SLib.GetPixmap('blue_mushroom_middle.png')
        ImageCache['BlueShroomR'] = SLib.GetPixmap('blue_mushroom_right.png')
        ImageCache['OrangeShroomL'] = SLib.GetPixmap('orange_mushroom_left.png')
        ImageCache['OrangeShroomM'] = SLib.GetPixmap('orange_mushroom_middle.png')
        ImageCache['OrangeShroomR'] = SLib.GetPixmap('orange_mushroom_right.png')

    def dataChanged(self):
        # get size/color
        self.color = self.parent.spritedata[4] & 1
        self.shroomsize = (self.parent.spritedata[5] >> 4) & 1
        self.height = 16 * (self.shroomsize + 1)

        # get width
        width = self.parent.spritedata[5] & 0xF
        if self.shroomsize == 0:
            self.width = (width << 4) + 32
            self.offset = (
                0 - (((width + 1) // 2) << 4),
                0,
            )
        else:
            self.width = (width << 5) + 64
            self.offset = (
                16 - (self.width / 2),
                -16,
            )

    def paint(self, painter):
        tilesize = 24 + (self.shroomsize * 24)
        if self.shroomsize == 0:
            if self.color == 0:
                color = 'Orange'
            else:
                color = 'Blue'
        else:
            if self.color == 0:
                color = 'Red'
            else:
                color = 'Green'

        painter.drawPixmap(0, 0, ImageCache[color + 'ShroomL'])
        painter.drawTiledPixmap(tilesize, 0, int((self.width * self.scale) - (tilesize * 2)), tilesize,
                                ImageCache[color + 'ShroomM'])
        painter.drawPixmap(int(self.width * self.scale) - tilesize, 0, ImageCache[color + 'ShroomR'])


class SpriteImage_ReplayBlock(SLib.SpriteImage_Static):  # 443
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ReplayBlock'],
            (-8, -16),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ReplayBlock', 'replay_block.png')


class SpriteImage_PreSwingingVine(SLib.SpriteImage_Static):  # 444
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PreSwingVine'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PreSwingVine', 'swing_vine.png')


class SpriteImage_CagePeachReal(SLib.SpriteImage_Static):  # 445
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['CagePeachReal'],
            (-18, -106),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('CagePeachReal', 'cage_peach_real.png')


class SpriteImage_UnderwaterLamp(SLib.SpriteImage):  # 447
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

        underwaterLampAuxImage = SLib.AuxiliaryImage(parent, 105, 105)
        underwaterLampAuxImage.image = ImageCache['UnderwaterLamp']
        underwaterLampAuxImage.setPos(-34, -34)
        self.aux.append(underwaterLampAuxImage)

        self.dimensions = (-4, -4, 24, 26)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('UnderwaterLamp', 'underwater_lamp.png')


class SpriteImage_MetalBar(SLib.SpriteImage_Static):  # 448
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MetalBar'],
            (0, -32),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MetalBar', 'metal_bar.png')


class SpriteImage_Pipe_EnterableUp(SpriteImage_PipeStationary):  # 450
    def dataChanged(self):
        self.length = (self.parent.spritedata[5] & 0xF) + 2
        super().dataChanged()


class SpriteImage_ScaredyRatDespawner(SLib.SpriteImage_Static):  # 451
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['ScaredyRatDespawner'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('ScaredyRatDespawner', 'scaredy_rat_despawner.png')


class SpriteImage_BowserDoor(SLib.SpriteImage_Static):  # 452
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['BowserDoor'],
            (-53, -130),
        )
        arenaOutline = SLib.AuxiliaryRectOutline(parent, 24, 24)
        arenaOutline.setIsBehindSprite(False)
        arenaOutline.setPos(91, 243)
        self.aux.append(arenaOutline)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BowserDoor', 'bowser_door.png')


class SpriteImage_Seaweed(SLib.SpriteImage_StaticMultiple):  # 453
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.parent.setZValue(24998)

    @staticmethod
    def loadImages():
        if 'Seaweed0' in ImageCache:
            return
        for i in range(4):
            ImageCache[f'Seaweed{i}'] = SLib.GetPixmap(f'seaweed_{i}.png')

    def dataChanged(self):
        SeaweedSizes = [0, 1, 2, 2, 3, 3]
        SeaweedXOffsets = [-15, -25, -29, -38]

        style = (self.parent.spritedata[5] & 0xF) % 6
        size = SeaweedSizes[style]

        self.image = ImageCache[f'Seaweed{size}']
        self.offset = (
            SeaweedXOffsets[size],
            16 - (self.image.height() / self.scale),
        )

        super().dataChanged()


class SpriteImage_HammerPlatform(SLib.SpriteImage):  # 455
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        w, h = ImageCache['HammerPlatform'].width(), ImageCache['HammerPlatform'].height()
        hammerPlatformAuxImage = SLib.AuxiliaryImage(parent, w, h)
        hammerPlatformAuxImage.image = ImageCache['HammerPlatform']
        hammerPlatformAuxImage.setPos(-24 * self.scale, -8 * self.scale)
        self.aux.append(hammerPlatformAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('HammerPlatform', 'hammer_platform.png')


class SpriteImage_BossBridge(SLib.SpriteImage_StaticMultiple):  # 456
    @staticmethod
    def loadImages():
        if 'BossBridgeL' in ImageCache:
            return
        ImageCache['BossBridgeL'] = SLib.GetPixmap('boss_bridge_left.png')
        ImageCache['BossBridgeM'] = SLib.GetPixmap('boss_bridge_middle.png')
        ImageCache['BossBridgeR'] = SLib.GetPixmap('boss_bridge_right.png')

    def dataChanged(self):
        style = (self.parent.spritedata[5] & 3) % 3
        self.image = (
            ImageCache['BossBridgeM'],
            ImageCache['BossBridgeR'],
            ImageCache['BossBridgeL'],
        )[style]

        super().dataChanged()


class SpriteImage_SpinningThinBars(SLib.SpriteImage):  # 457
    def __init__(self, parent):
        super().__init__(parent)
        self.parent.setZValue(24999)

        w, h = ImageCache['SpinningThinBars'].width(), ImageCache['SpinningThinBars'].height()
        spinningThinBarsAuxImage = SLib.AuxiliaryImage(parent, w, h)
        spinningThinBarsAuxImage.image = ImageCache['SpinningThinBars']
        spinningThinBarsAuxImage.setPos(-115.4 * self.scale, -115.4 * self.scale)
        self.aux.append(spinningThinBarsAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SpinningThinBars', 'spinning_thin_bars.png')


class SpriteImage_LongMetalBar(SLib.SpriteImage):  # 458
    def __init__(self, parent):
        super().__init__(parent)
        i = ImageCache['LongMetalBar']
        longMetalBarAuxImage = SLib.AuxiliaryImage(parent, i.width(), i.height())
        longMetalBarAuxImage.image = i
        longMetalBarAuxImage.setSize(i.width(), i.height(), -252, -24)
        self.aux.append(longMetalBarAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LongMetalBar', 'long_metal_bar.png')


class SpriteImage_SilverGearBlock(SLib.SpriteImage_StaticMultiple):  # 460
    @staticmethod
    def loadImages():
        if 'SilverGearBlockDown3' in ImageCache:
            return
        for gear in range(4):
            image = SLib.GetImage(f'silver_gear_block_{gear}.png')
            if image is None:
                continue

            ImageCache[f'SilverGearBlockUp{gear}'] = QtGui.QPixmap.fromImage(image)
            ImageCache[f'SilverGearBlockDown{gear}'] = QtGui.QPixmap.fromImage(image.mirrored(True, True))

    def dataChanged(self):
        style = self.parent.spritedata[5] & 3
        flipped = (self.parent.spritedata[5] >> 4) & 1

        if flipped:
            self.image = ImageCache[f'SilverGearBlockDown{style}']
        else:
            self.image = ImageCache[f'SilverGearBlockUp{style}']

        super().dataChanged()


class SpriteImage_EnormousBlock(SLib.SpriteImage):  # 462
    def __init__(self, parent):
        super().__init__(parent, 1.5)

        self.aux.append(SLib.AuxiliaryRectOutline(parent, 24, 24))
        self.aux.append(
            SLib.AuxiliaryPainterPath(parent, QtGui.QPainterPath(), 24, 24)
        )
        self.aux.append(
            SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal)
        )

        self.spikes = []
        for height in (28, 16, 41, 47, 31):
            spikes = []
            for direction in range(2):
                # This has to be within the loop because the
                # following commands transpose them
                if direction == 0:
                    points = ((0, 0), (24, 12))
                else:
                    # faces right
                    points = ((24, 0), (0, 12))

                painterPath = QtGui.QPainterPath()
                painterPath.moveTo(direction * 24, 0)
                for i in range(height):
                    for point in points:
                        painterPath.lineTo(QtCore.QPointF(point[0], point[1] + i * 24))
                painterPath.lineTo(QtCore.QPointF(direction * 24, height * 24))
                painterPath.closeSubpath()
                spikes.append(painterPath)
            self.spikes.append(spikes)

    def dataChanged(self):
        if (
            not isinstance(self.aux[0], SLib.AuxiliaryRectOutline)
            or not isinstance(self.aux[1], SLib.AuxiliaryPainterPath)
            or not isinstance(self.aux[2], SLib.AuxiliaryTrackObject)
        ):
            return
        # get sprite data
        size = (self.parent.spritedata[5] >> 1) & 7
        direction = self.parent.spritedata[2] & 1
        distance = (self.parent.spritedata[4] >> 4) + 1
        side = self.parent.spritedata[5] & 1

        # update the platform
        realsize = ((18, 28), (18, 16), (18, 41), (18, 47), (24, 31))[size]
        self.aux[0].setSize(realsize[0] * 24 - 24, realsize[1] * 24)
        if side == 0:
            self.aux[0].setPos(0, 0)
        else:
            self.aux[0].setPos(24, 0)

        # update the spikes
        self.aux[1].setSize(48, realsize[1] * 24 + 24)
        if side == 0:
            self.aux[1].setPos(realsize[0] * 24 - 24, 0)
        else:
            self.aux[1].setPos(0, 0)
        self.aux[1].setPath(self.spikes[size][side])

        # update the track
        self.aux[2].setSize(distance * 16, 16)
        halfheight = realsize[1] * 12 - 12
        halfwidth = realsize[0] * 12
        if direction == 0:
            self.aux[2].setPos(halfwidth, halfheight)
        else:
            self.aux[2].setPos(halfwidth - distance * 24, halfheight)


class SpriteImage_Glare(SLib.SpriteImage):  # 463
    def __init__(self, parent):
        super().__init__(parent)
        sunGlareAuxImage = SLib.AuxiliaryImage(parent, 1000, 1000)
        sunGlareAuxImage.image = ImageCache['SunGlare']
        sunGlareAuxImage.setSize(9 * 24, 9 * 24, -4 * 24 - 5, -4 * 24 - 20)
        self.aux.append(sunGlareAuxImage)

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SunGlare', 'glare.png')


class SpriteImage_SwingingVine(SLib.SpriteImage_StaticMultiple):  # 464
    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SwingVine', 'swing_vine.png')
        SLib.loadIfNotInImageCache('SwingChain', 'swing_chain.png')

    def dataChanged(self):
        style = self.parent.spritedata[5] & 1
        self.image = ImageCache['SwingVine'] if not style else ImageCache['SwingChain']

        super().dataChanged()


class SpriteImage_LavaIronBlock(SLib.SpriteImage_Static):  # 466
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['LavaIronBlock'],
            (-1, -1),
        )

        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Horizontal))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('LavaIronBlock', 'lava_iron_block.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        direction = self.parent.spritedata[2] & 3
        distance = (self.parent.spritedata[4] & 0xF0) >> 4

        if direction <= 1: # horizontal
            self.aux[0].direction = 1
            self.aux[0].setSize((distance * 16) + 16, 16)
        else: # vertical
            self.aux[0].direction = 2
            self.aux[0].setSize(16, (distance * 16) + 16)

        if direction == 0: # right
            self.aux[0].setPos(self.width + 48, self.height / 2)
        elif direction == 1: # left
            self.aux[0].setPos((-distance * 24) + 2, self.height / 2)
        elif direction == 2: # up
            self.aux[0].setPos((self.width * 0.75) - 12, (-distance * 24))
        else: # down
            self.aux[0].setPos((self.width * 0.75) - 12, self.height)

        super().dataChanged()


class SpriteImage_MovingGemBlock(SLib.SpriteImage_Static):  # 467
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['MovingGemBlock'],
        )

        self.aux.append(SLib.AuxiliaryTrackObject(parent, 16, 16, SLib.AuxiliaryTrackObject.Vertical))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MovingGemBlock', 'moving_gem_block.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        direction = self.parent.spritedata[2] & 1
        distance = (self.parent.spritedata[4] & 0xF0) >> 4

        self.aux[0].setSize(16, (distance * 16) + 16)
        if direction == 0: # up
            self.aux[0].setPos(self.width / 2, -distance * 24)
        else: # down
            self.aux[0].setPos(self.width / 2, self.height - 8)

        super().dataChanged()


class SpriteImage_BoltPlatform(SLib.SpriteImage):  # 469
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.spritebox.shown = False

    @staticmethod
    def loadImages():
        if 'BoltPlatformL' in ImageCache:
            return
        ImageCache['BoltPlatformL'] = SLib.GetPixmap('bolt_platform_left.png')
        ImageCache['BoltPlatformM'] = SLib.GetPixmap('bolt_platform_middle.png')
        ImageCache['BoltPlatformR'] = SLib.GetPixmap('bolt_platform_right.png')

    def dataChanged(self):
        self.offset = (0, -2)
        super().dataChanged()

        length = self.parent.spritedata[5] & 0xF
        self.width = (length + 2) * 16

    def paint(self, painter):
        super().paint(painter)

        painter.drawPixmap(0, 0, ImageCache['BoltPlatformL'])
        painter.drawTiledPixmap(24, 3, int(self.width * self.scale) - 48, 24, ImageCache['BoltPlatformM'])
        painter.drawPixmap(int(self.width * self.scale) - 24, 0, ImageCache['BoltPlatformR'])


class SpriteImage_BoltPlatformWire(SLib.SpriteImage_Static):  # 470
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['BoltPlatformWire'],
            (5, -240),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('BoltPlatformWire', 'bolt_platform_wire.png')


class SpriteImage_PotPlatform(SLib.SpriteImage_Static):  # 471
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['PotPlatform'],
            (-14 / 1.5, -2),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('PotPlatform', 'pot_platform.png')


class SpriteImage_IceFloeGenerator(SLib.SpriteImage):  # 472
    def __init__(self, parent):
        super().__init__(parent)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 96, 120, 0, -96))


class SpriteImage_FloatingIceFloeGenerator(SLib.SpriteImage):  # 473
    def __init__(self, parent):
        super().__init__(parent)
        self.aux.append(SLib.AuxiliaryRectOutline(parent, 96, 96, 0, 24))


class SpriteImage_IceFloe(SLib.SpriteImage_StaticMultiple):  # 475
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.alpha = 0.65

    @staticmethod
    def loadImages():
        if 'IceFloe0' in ImageCache:
            return

        for size in range(13):
            image = SLib.GetImage(f'ice_floe_{size}.png')
            if image is None:
                continue

            ImageCache[f'IceFloe{size}'] = QtGui.QPixmap.fromImage(image)

    def dataChanged(self):

        size = self.parent.spritedata[5] & 15

        if size > 12:
            size = 0

        self.offset = (
            (-1, -32),  # 0: 3x3
            (-2, -48),  # 1: 4x4
            (-2, -64),  # 2: 5x5
            (-2, -32),  # 3: 4x3
            (-2, -48),  # 4: 5x4
            (-3, -80),  # 5: 7x6
            (-3, -160),  # 6: 16x11
            (-3, -112),  # 7: 11x8
            (-1, -48),  # 8: 2x4
            (-2, -48),  # 9: 3x4
            (-2.5, -96),  # 10: 6x7
            (-1, -64),  # 11: 2x5
            (-1, -64),  # 12: 3x5
        )[size]

        self.image = ImageCache[f'IceFloe{size}']

        super().dataChanged()


class SpriteImage_FlyingWrench(SLib.SpriteImage_Static):  # 476
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['Wrench'],
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('Wrench', 'wrench.png')


class SpriteImage_SuperGuideBlock(SLib.SpriteImage_StaticMultiple):  # 477
    def __init__(self, parent):
        super().__init__(
            parent,
            1.5,
            ImageCache['SuperGuide'],
            (-4, -4),
        )

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('SuperGuide', 'superguide_block.png')

    def dataChanged(self):
        midway = self.parent.spritedata[5] & 1
        if midway:
            self.alpha = 0.5
        else:
            self.alpha = 1.0


class SpriteImage_BowserSwitchSm(common.SpriteImage_Switch):  # 478
    def __init__(self, parent):
        super().__init__(parent, 1.5)
        self.switchType = 'E'

    def dataChanged(self):
        self.offset = (0, 0)
        super().dataChanged()


class SpriteImage_BowserSwitchLg(SLib.SpriteImage_StaticMultiple):  # 479
    @staticmethod
    def loadImages():
        if 'ELSwitch' in ImageCache:
            return
        elg = SLib.GetImage('e_switch_lg.png')
        if elg is None:
            return

        ImageCache['ELSwitch'] = QtGui.QPixmap.fromImage(elg)
        ImageCache['ELSwitchU'] = QtGui.QPixmap.fromImage(elg.mirrored(True, True))

    def dataChanged(self):
        midway = (self.parent.spritedata[2] >> 6) & 1
        upsideDown = self.parent.spritedata[5] & 1
        shiftY = self.parent.spritedata[3] & 0xF
        shiftX = (self.parent.spritedata[5] >> 4) & 0xF

        if midway:
            self.alpha = 0.5
        else:
            self.alpha = 1.0

        if shiftX != 0:
            self.xOffset = -7
        else:
            self.xOffset = -15

        if not upsideDown:
            self.image = ImageCache['ELSwitch']

            if shiftY != 0:
                self.yOffset = -40
            else:
                self.yOffset = -24
        else:
            self.image = ImageCache['ELSwitchU']

            if shiftY != 0:
                self.yOffset = 16
            else:
                self.yOffset = 0

        super().dataChanged()


class SpriteImage_MortonSkewer(SLib.SpriteImage):  # 480
    def __init__(self, parent):
        super().__init__(parent)
        self.spritebox.shown = False
        self.dimensions = (0, -368, 64, 410)
        self.aux.append(SLib.AuxiliaryTrackObject(parent, 36, 591, SLib.AuxiliaryTrackObject.Vertical))

    @staticmethod
    def loadImages():
        SLib.loadIfNotInImageCache('MortonSkewerM', 'skewer_down_m_0.png')
        SLib.loadIfNotInImageCache('MortonSkewerE', 'skewer_down_e_0.png')

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryTrackObject):
            return

        self.aux[0].setPos(36, 591)
        self.aux[0].setSize(16, 160)

    def paint(self, painter):
        painter.drawTiledPixmap(0, 0, 98, 576, ImageCache['MortonSkewerM'])
        painter.drawPixmap(0, 576, ImageCache['MortonSkewerE'])


class SpriteImage_FinalBossRubble(SLib.SpriteImage_StaticMultiple):  # 481
    def __init__(self, parent):
        super().__init__(parent)

    @staticmethod
    def loadImages():
        if 'FinalBossRubble0' in ImageCache:
            return
        for size in range(2):
            image = SLib.GetImage(f'final_boss_rubble_{size}.png')
            if image is None:
                continue

            ImageCache[f'FinalBossRubble{size}'] = QtGui.QPixmap.fromImage(image)

    def dataChanged(self):
        size = self.parent.spritedata[5] & 1

        self.image = ImageCache[f'FinalBossRubble{size}']

        super().dataChanged()


class SpriteImage_FinalBossEffects(SLib.SpriteImage):  # 482
    def __init__(self, parent):
        super().__init__(parent)
        finalBossEffectsAuxImage = SLib.AuxiliaryImage(parent, 3612, 672)
        finalBossEffectsAuxImage.image = ImageCache['FinalBossEffects0']
        finalBossEffectsAuxImage.setPos(-228, -555)
        self.aux.append(finalBossEffectsAuxImage)
        self.parent.setZValue(24999)

    @staticmethod
    def loadImages():
        if 'FinalBossEffects0' in ImageCache:
            return

        for i in range(3):
            image = SLib.GetImage(f'final_boss_effects_{i}.png')
            if image is None:
                continue

            ImageCache[f'FinalBossEffects{i}'] = QtGui.QPixmap.fromImage(image)

    def dataChanged(self):
        if not isinstance(self.aux[0], SLib.AuxiliaryImage):
            return

        style = self.parent.spritedata[5] & 15

        # Styles greater than 2 load nothing
        if style > 2:
            self.aux[0].image = None

        else:
            self.aux[0].image = ImageCache[f'FinalBossEffects{style}']

            if style == 0:
                self.aux[0].setPos(-228, -555)
            elif style == 1:
                self.aux[0].setPos(-228, -408)
            else:
                self.aux[0].setPos(-24, -192)


################################################################
################################################################
################################################################
################################################################


ImageClasses = {
    0: SpriteImage_MeasureJump,
    9: SpriteImage_CharacterSpawner,
    20: SpriteImage_Goomba,
    21: SpriteImage_ParaGoomba,
    23: SpriteImage_HorzMovingPlatform,
    24: SpriteImage_BuzzyBeetle,
    25: SpriteImage_Spiny,
    26: SpriteImage_UpsideDownSpiny,
    27: SpriteImage_DSStoneBlock_Vert,
    28: SpriteImage_DSStoneBlock_Horz,
    30: SpriteImage_OldStoneBlock_NoSpikes,
    31: SpriteImage_VertMovingPlatform,
    32: SpriteImage_StarCoinRegular,
    40: SpriteImage_QSwitch,
    41: SpriteImage_PSwitch,
    42: SpriteImage_ExcSwitch,
    43: SpriteImage_QSwitchBlock,
    44: SpriteImage_PSwitchBlock,
    45: SpriteImage_ExcSwitchBlock,
    46: SpriteImage_Podoboo,
    47: SpriteImage_Thwomp,
    48: SpriteImage_GiantThwomp,
    49: SpriteImage_UnusedSeesaw,
    50: SpriteImage_FallingPlatform,
    51: SpriteImage_TiltingGirder,
    52: SpriteImage_UnusedRotPlatforms,
    53: SpriteImage_Quicksand,
    54: SpriteImage_Lakitu,
    55: SpriteImage_UnusedRisingSeesaw,
    56: SpriteImage_RisingTiltGirder,
    57: SpriteImage_KoopaTroopa,
    58: SpriteImage_KoopaParatroopa,
    59: SpriteImage_LineTiltGirder,
    60: SpriteImage_SpikeTop,
    61: SpriteImage_BigBoo,
    62: SpriteImage_SpinningFirebar,
    63: SpriteImage_SpikeBall,
    64: SpriteImage_OutdoorsFog,
    65: SpriteImage_PipePiranhaUp,
    66: SpriteImage_PipePiranhaDown,
    67: SpriteImage_PipePiranhaRight,
    68: SpriteImage_PipePiranhaLeft,
    69: SpriteImage_PipeFiretrapUp,
    70: SpriteImage_PipeFiretrapDown,
    71: SpriteImage_PipeFiretrapRight,
    72: SpriteImage_PipeFiretrapLeft,
    73: SpriteImage_GroundPiranha,
    74: SpriteImage_BigGroundPiranha,
    75: SpriteImage_GroundFiretrap,
    76: SpriteImage_BigGroundFiretrap,
    77: SpriteImage_ShipKey,
    78: SpriteImage_CloudTrampoline,
    80: SpriteImage_FireBro,
    81: SpriteImage_OldStoneBlock_SpikesLeft,
    82: SpriteImage_OldStoneBlock_SpikesRight,
    83: SpriteImage_OldStoneBlock_SpikesLeftRight,
    84: SpriteImage_OldStoneBlock_SpikesTop,
    85: SpriteImage_OldStoneBlock_SpikesBottom,
    86: SpriteImage_OldStoneBlock_SpikesTopBottom,
    87: SpriteImage_TrampolineWall,
    92: SpriteImage_BulletBillLauncher,
    93: SpriteImage_BanzaiBillLauncher,
    94: SpriteImage_BoomerangBro,
    95: SpriteImage_HammerBroNormal,
    96: SpriteImage_RotationControllerSwaying,
    97: SpriteImage_RotationControlledSolidBetaPlatform,
    98: SpriteImage_GiantSpikeBall,
    99: SpriteImage_PipeEnemyGenerator,
    100: SpriteImage_Swooper,
    101: SpriteImage_Bobomb,
    102: SpriteImage_Broozer,
    103: SpriteImage_PlatformGenerator,
    104: SpriteImage_AmpNormal,
    105: SpriteImage_Pokey,
    106: SpriteImage_LinePlatform,
    107: SpriteImage_RotationControlledPassBetaPlatform,
    108: SpriteImage_AmpLine,
    109: SpriteImage_ChainBall,
    110: SpriteImage_Sunlight,
    111: SpriteImage_Blooper,
    112: SpriteImage_BlooperBabies,
    113: SpriteImage_Flagpole,
    114: SpriteImage_FlameCannon,
    115: SpriteImage_Cheep,
    116: SpriteImage_CoinCheep,
    117: SpriteImage_PulseFlameCannon,
    118: SpriteImage_DryBones,
    119: SpriteImage_GiantDryBones,
    120: SpriteImage_SledgeBro,
    122: SpriteImage_OneWayPlatform,
    123: SpriteImage_UnusedCastlePlatform,
    125: SpriteImage_FenceKoopaHorz,
    126: SpriteImage_FenceKoopaVert,
    127: SpriteImage_FlipFence,
    128: SpriteImage_FlipFenceLong,
    129: SpriteImage_4Spinner,
    130: SpriteImage_Wiggler,
    131: SpriteImage_Boo,
    132: SpriteImage_UnusedBlockPlatform1,
    133: SpriteImage_StalagmitePlatform,
    134: SpriteImage_Crow,
    135: SpriteImage_HangingPlatform,
    136: SpriteImage_RotBulletLauncher,
    137: SpriteImage_SkewerDown,
    138: SpriteImage_Water,
    139: SpriteImage_Lava,
    140: SpriteImage_SkewerUp,
    141: SpriteImage_SkewerRight,
    142: SpriteImage_SkewerLeft,
    143: SpriteImage_Arrow,
    144: SpriteImage_RedCoin,
    145: SpriteImage_FloatingBarrel,
    146: SpriteImage_ChainChomp,
    147: SpriteImage_Coin,
    148: SpriteImage_Spring,
    149: SpriteImage_RotationControllerSpinning,
    151: SpriteImage_Porcupuffer,
    153: SpriteImage_QSwitchUnused,
    155: SpriteImage_StarCoinLineControlled,
    156: SpriteImage_RedCoinRing,
    157: SpriteImage_BigBrick,
    158: SpriteImage_FireSnake,
    160: SpriteImage_UnusedBlockPlatform2,
    161: SpriteImage_PipeBubbles,
    166: SpriteImage_SnakeBlock,
    170: SpriteImage_ChestnutGoomba,
    171: SpriteImage_PowerupBubble,
    172: SpriteImage_ScrewMushroomWithBolt,
    173: SpriteImage_GiantFloatingLog,
    174: SpriteImage_OneWayGate,
    175: SpriteImage_FlyingQBlock,
    176: SpriteImage_RouletteBlock,
    177: SpriteImage_FireChomp,
    178: SpriteImage_ScalePlatform,
    179: SpriteImage_SpecialExit,
    180: SpriteImage_CheepChomp,
    182: SpriteImage_EventDoor,
    185: SpriteImage_ToadBalloon,
    187: SpriteImage_PlayerBlock,
    188: SpriteImage_MidwayFlag,
    189: SpriteImage_LarryKoopa,
    190: SpriteImage_TiltingGirderUnused,
    191: SpriteImage_TileEvent,
    192: SpriteImage_LarryKoopaCastleBoss,
    193: SpriteImage_Urchin,
    194: SpriteImage_MegaUrchin,
    195: SpriteImage_HuckitCrab,
    196: SpriteImage_Fishbones,
    197: SpriteImage_Clam,
    198: SpriteImage_GiantGoomba,
    199: SpriteImage_MegaGoomba,
    200: SpriteImage_Microgoomba,
    201: SpriteImage_Icicle,
    202: SpriteImage_MGCannon,
    203: SpriteImage_Chest,
    204: SpriteImage_RollObjSpawner,
    205: SpriteImage_GiantBubbleNormal,
    206: SpriteImage_Zoom,
    207: SpriteImage_QBlock,
    208: SpriteImage_QBlockUnused,
    209: SpriteImage_BrickBlock,
    211: SpriteImage_BowserJr1stController,
    212: SpriteImage_RollingHill,
    214: SpriteImage_FreefallPlatform,
    216: SpriteImage_Poison,
    219: SpriteImage_LineBlock,
    221: SpriteImage_InvisibleBlock,
    222: SpriteImage_ConveyorSpike,
    223: SpriteImage_SpringBlock,
    224: SpriteImage_JumboRay,
    225: SpriteImage_FloatingCoin,
    226: SpriteImage_GiantBubbleUnused,
    227: SpriteImage_PipeCannon,
    228: SpriteImage_ExtendShroom,
    229: SpriteImage_SandPillar,
    230: SpriteImage_Bramball,
    231: SpriteImage_WiggleShroom,
    232: SpriteImage_MechaKoopa,
    233: SpriteImage_Bulber,
    237: SpriteImage_PCoin,
    238: SpriteImage_Foo,
    240: SpriteImage_GiantWiggler,
    242: SpriteImage_FallingLedgeBar,
    247: SpriteImage_CheepFormation,
    252: SpriteImage_EventDeactivBlock,
    253: SpriteImage_RotControlledCoin,
    254: SpriteImage_RotControlledPipe,
    255: SpriteImage_RotatingQBlock,
    257: SpriteImage_MoveWhenOnMetalLavaBlock,
    256: SpriteImage_RotatingBrickBlock,
    259: SpriteImage_RegularDoor,
    260: SpriteImage_MovementController_TwoWayLine,
    261: SpriteImage_OldStoneBlock_MovementControlled,
    262: SpriteImage_PoltergeistItem,
    263: SpriteImage_WaterPiranha,
    264: SpriteImage_WalkingPiranha,
    265: SpriteImage_FallingIcicle,
    266: SpriteImage_RotatingFence,
    267: SpriteImage_TiltGrate,
    268: SpriteImage_LavaGeyser,
    269: SpriteImage_Parabomb,
    271: SpriteImage_ScaredyRat,
    272: SpriteImage_IceBro,
    274: SpriteImage_CastleGear,
    275: SpriteImage_FiveEnemyRaft,
    276: SpriteImage_GhostDoor,
    277: SpriteImage_TowerDoor,
    278: SpriteImage_CastleDoor,
    280: SpriteImage_GiantIceBlock,
    285: SpriteImage_RiseFallWater,
    286: SpriteImage_WoodCircle,
    287: SpriteImage_PathIceBlock,
    288: SpriteImage_RollingBarrel,
    289: SpriteImage_Box,
    291: SpriteImage_Parabeetle,
    292: SpriteImage_HeavyParabeetle,
    294: SpriteImage_IceCube,
    295: SpriteImage_NutPlatform,
    296: SpriteImage_MegaBuzzy,
    297: SpriteImage_DragonCoaster,
    298: SpriteImage_LongCannon,
    299: SpriteImage_CannonMulti,
    300: SpriteImage_RotCannon,
    301: SpriteImage_RotCannonPipe,
    303: SpriteImage_MontyMole,
    304: SpriteImage_RotFlameCannon,
    305: SpriteImage_LightCircle,
    306: SpriteImage_RotSpotlight,
    308: SpriteImage_HammerBroPlatform,
    309: SpriteImage_SynchroFlameJet,
    310: SpriteImage_ArrowSign,
    311: SpriteImage_MegaIcicle,
    314: SpriteImage_BubbleGen,
    315: SpriteImage_Bolt,
    316: SpriteImage_BoltBox,
    318: SpriteImage_BoxGenerator,
    319: SpriteImage_UnusedWiimoteDoor,
    320: SpriteImage_UnusedSlidingWiimoteDoor,
    321: SpriteImage_ArrowBlock,
    323: SpriteImage_BooCircle,
    325: SpriteImage_GhostHouseStand,
    326: SpriteImage_KingBill,
    327: SpriteImage_LinePlatformBolt,
    328: SpriteImage_BubbleCannon,
    330: SpriteImage_RopeLadder,
    331: SpriteImage_DishPlatform,
    333: SpriteImage_PlayerBlockPlatform,
    334: SpriteImage_CheepGiant,
    335: SpriteImage_CheepSchool,
    336: SpriteImage_WendyKoopa,
    337: SpriteImage_IggyKoopa,
    338: SpriteImage_MovingBulletBillLauncher,
    339: SpriteImage_Pipe_MovingUp,
    340: SpriteImage_LemmyKoopa,
    341: SpriteImage_BigShell,
    342: SpriteImage_Muncher,
    343: SpriteImage_Fuzzy,
    344: SpriteImage_MortonKoopa,
    345: SpriteImage_ChainHolder,
    346: SpriteImage_HangingChainPlatform,
    347: SpriteImage_RoyKoopa,
    348: SpriteImage_LudwigVonKoopa,
    349: SpriteImage_MortonKoopaCastleBoss,
    352: SpriteImage_RockyWrench,
    353: SpriteImage_Pipe_MovingDown,
    354: SpriteImage_BrownTowerBlockTwoWayLine,
    355: SpriteImage_RollingHillWith1Pipe,
    356: SpriteImage_BrownTowerBlockNormal,
    357: SpriteImage_Fruit,
    358: SpriteImage_LavaParticles,
    359: SpriteImage_WallLantern,
    360: SpriteImage_RollingHillWith8Pipes,
    361: SpriteImage_CrystalBlock,
    362: SpriteImage_ColoredBox,
    364: SpriteImage_RoyKoopaCastleBoss,
    365: SpriteImage_LudwigVonKoopaCastleBoss,
    366: SpriteImage_CubeKinokoRot,
    367: SpriteImage_CubeKinokoLine,
    368: SpriteImage_FlashRaft,
    369: SpriteImage_SlidingPenguin,
    370: SpriteImage_CloudBlock,
    371: SpriteImage_RollingHillCoin,
    372: SpriteImage_IggyKoopaCastleBoss,
    373: SpriteImage_RaftWater,
    374: SpriteImage_SnowWind,
    375: SpriteImage_WendyKoopaCastleBoss,
    376: SpriteImage_MovingFence,
    377: SpriteImage_Pipe_Up,
    378: SpriteImage_Pipe_Down,
    379: SpriteImage_Pipe_Right,
    380: SpriteImage_Pipe_Left,
    381: SpriteImage_LemmyKoopaCastleBoss,
    382: SpriteImage_ScrewMushroomNoBolt,
    383: SpriteImage_KamekController,
    384: SpriteImage_PipeCooliganGenerator,
    385: SpriteImage_IceBlock,
    386: SpriteImage_PowBlock,
    387: SpriteImage_Bush,
    388: SpriteImage_Barrel,
    389: SpriteImage_StarCoinBoltControlled,
    390: SpriteImage_BoltControlledCoin,
    391: SpriteImage_GlowBlock,
    393: SpriteImage_PropellerBlock,
    394: SpriteImage_LemmyBall,
    395: SpriteImage_SpinyCheep,
    396: SpriteImage_MoveWhenOn,
    397: SpriteImage_GhostHouseBox,
    398: SpriteImage_LongSkewerRight,
    400: SpriteImage_LongSkewerLeft,
    401: SpriteImage_MassiveSkewerDown,
    402: SpriteImage_LineQBlock,
    403: SpriteImage_LineBrickBlock,
    404: SpriteImage_MassiveSkewerUp,
    405: SpriteImage_BowserJr2ndController,
    406: SpriteImage_BowserJr3rdController,
    407: SpriteImage_BossControllerCastleBoss,
    411: SpriteImage_ToadHouseBalloonUnused,
    412: SpriteImage_ToadHouseBalloonUsed,
    413: SpriteImage_WendyRing,
    414: SpriteImage_Gabon,
    415: SpriteImage_BetaLarryKoopa,
    416: SpriteImage_InvisibleOneUp,
    417: SpriteImage_SpinjumpCoin,
    418: SpriteImage_BanzaiGen,
    419: SpriteImage_Bowser,
    420: SpriteImage_GiantGlowBlock,
    421: SpriteImage_UnusedGhostDoor,
    422: SpriteImage_ToadQBlock,
    423: SpriteImage_ToadBrickBlock,
    424: SpriteImage_PalmTree,
    425: SpriteImage_Jellybeam,
    427: SpriteImage_Kamek,
    428: SpriteImage_MGPanel,
    431: SpriteImage_BowserController,
    432: SpriteImage_Toad,
    433: SpriteImage_FloatingQBlock,
    434: SpriteImage_WarpCannon,
    435: SpriteImage_GhostFog,
    437: SpriteImage_PurplePole,
    438: SpriteImage_ShapeBlocks,
    439: SpriteImage_CagePeachFake,
    440: SpriteImage_HorizontalRope,
    441: SpriteImage_MushroomPlatform,
    443: SpriteImage_ReplayBlock,
    444: SpriteImage_PreSwingingVine,
    445: SpriteImage_CagePeachReal,
    447: SpriteImage_UnderwaterLamp,
    448: SpriteImage_MetalBar,
    450: SpriteImage_Pipe_EnterableUp,
    451: SpriteImage_ScaredyRatDespawner,
    452: SpriteImage_BowserDoor,
    453: SpriteImage_Seaweed,
    455: SpriteImage_HammerPlatform,
    456: SpriteImage_BossBridge,
    457: SpriteImage_SpinningThinBars,
    458: SpriteImage_LongMetalBar,
    460: SpriteImage_SilverGearBlock,
    462: SpriteImage_EnormousBlock,
    463: SpriteImage_Glare,
    464: SpriteImage_SwingingVine,
    466: SpriteImage_LavaIronBlock,
    467: SpriteImage_MovingGemBlock,
    469: SpriteImage_BoltPlatform,
    470: SpriteImage_BoltPlatformWire,
    471: SpriteImage_PotPlatform,
    472: SpriteImage_IceFloeGenerator,
    473: SpriteImage_FloatingIceFloeGenerator,
    475: SpriteImage_IceFloe,
    476: SpriteImage_FlyingWrench,
    477: SpriteImage_SuperGuideBlock,
    478: SpriteImage_BowserSwitchSm,
    479: SpriteImage_BowserSwitchLg,
    480: SpriteImage_MortonSkewer,
    481: SpriteImage_FinalBossRubble,
    482: SpriteImage_FinalBossEffects,
}
